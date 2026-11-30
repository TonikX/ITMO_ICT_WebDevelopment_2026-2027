"""Booking validation, frozen pricing and cancellation."""

from datetime import UTC, timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from bookings.models import Booking
from club.exceptions import ConflictError
from club.models import OpeningHours, Table
from club.services import lock_catalog


def create_booking(*, actor, table_id, starts_at, ends_at):
    if any(timezone.is_naive(value) for value in [starts_at, ends_at]):
        raise ValidationError("Укажите дату и время с часовым поясом.")
    starts_at, ends_at = starts_at.astimezone(UTC), ends_at.astimezone(UTC)
    start, end = timezone.localtime(starts_at), timezone.localtime(ends_at)
    duration = ends_at - starts_at
    if not timedelta(minutes=30) <= duration <= timedelta(hours=4) or start.date() != end.date():
        raise ValidationError("Бронь должна длиться 30–240 минут и закончиться в тот же день.")
    if any(value.minute % 30 or value.second or value.microsecond for value in [start, end]):
        raise ValidationError("Начало и окончание должны быть кратны 30 минутам.")
    try:
        with transaction.atomic():
            lock_catalog()
            table = Table.objects.select_related("tariff").get(pk=table_id)
            hours = OpeningHours.objects.get(pk=start.isoweekday())
            if starts_at <= timezone.now():
                raise ValidationError("Начало бронирования должно быть в будущем.")
            if not table.is_active or not table.tariff.is_active:
                raise ConflictError("Стол или его тариф недоступен для бронирования.")
            if hours.is_closed or start.time() < hours.opens_at or end.time() > hours.closes_at:
                raise ValidationError("Выбранный интервал выходит за часы работы клуба.")
            if table.bookings.filter(
                status="confirmed", starts_at__lt=ends_at, ends_at__gt=starts_at
            ).exists():
                raise ConflictError("На выбранное время стол уже забронирован.")
            total = (table.tariff.hourly_price * Decimal(duration.total_seconds()) / 3600).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            return Booking.objects.create(
                user=actor,
                table=table,
                tariff=table.tariff,
                starts_at=starts_at,
                ends_at=ends_at,
                total_price=total,
            )
    except IntegrityError as error:
        if error.__cause__.diag.constraint_name == "booking_no_confirmed_overlap":
            raise ConflictError("На выбранное время стол уже забронирован.") from error
        raise


@transaction.atomic
def cancel_booking(*, actor, booking_id):
    lock_catalog()
    booking = Booking.objects.get(pk=booking_id)
    if not actor.is_staff and booking.user_id != actor.pk:
        raise PermissionDenied("Нельзя отменить чужое бронирование.")
    if booking.status == Booking.Status.CANCELLED:
        return booking
    if timezone.now() >= (booking.ends_at if actor.is_staff else booking.starts_at):
        raise ConflictError("Срок отмены этого бронирования истёк.")
    booking.status, booking.cancelled_at = Booking.Status.CANCELLED, timezone.now()
    booking.save(update_fields=["status", "cancelled_at"])
    return booking
