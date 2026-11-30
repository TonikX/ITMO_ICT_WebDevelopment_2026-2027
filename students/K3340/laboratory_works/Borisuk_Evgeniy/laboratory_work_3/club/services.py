"""Shared catalog checks executed in the same transaction as saving."""

from django.db import transaction
from django.utils import timezone

from bookings.models import Booking
from club.exceptions import ConflictError
from club.models import OpeningHours, Table, Tariff


def lock_catalog():
    # One permanent weekday row serializes catalog and booking changes.
    OpeningHours.objects.select_for_update().get(pk=1)


@transaction.atomic
def save_catalog(instance, data):
    lock_catalog()
    if instance.pk:
        instance = type(instance).objects.get(pk=instance.pk)
    old_type = instance.billiard_type_id if isinstance(instance, Table) else None
    for name, value in data.items():
        setattr(instance, name, value)
    unfinished = Booking.objects.filter(status=Booking.Status.CONFIRMED, ends_at__gt=timezone.now())
    if isinstance(instance, Table):
        if instance.pk and (not instance.is_active or instance.billiard_type_id != old_type):
            if unfinished.filter(table=instance).exists():
                raise ConflictError("Сначала обработайте незавершённые брони этого стола.")
        if instance.is_active and not Tariff.objects.get(pk=instance.tariff_id).is_active:
            raise ConflictError("Нельзя назначить неактивный тариф доступному столу.")
    if isinstance(instance, Tariff) and not instance.is_active:
        if instance.tables.filter(is_active=True).exists():
            raise ConflictError("Сначала переназначьте тариф доступным столам или отключите их.")
    if isinstance(instance, OpeningHours):
        if instance.is_closed:
            for name in ["opens_at", "closes_at"]:
                if name not in data:
                    setattr(instance, name, None)
        instance.full_clean()
        for booking in unfinished:
            start, end = timezone.localtime(booking.starts_at), timezone.localtime(booking.ends_at)
            if start.isoweekday() == instance.weekday and (
                instance.is_closed
                or start.time() < instance.opens_at
                or end.time() > instance.closes_at
            ):
                raise ConflictError("Новое расписание исключает существующее бронирование.")
    instance.full_clean()
    instance.save()
    return instance
