from dateutil.relativedelta import relativedelta
from django.db import IntegrityError, transaction
from django.db.models import Max, Subquery
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import BookCopy, CopyRoomHistory, Loan, Reader, ReaderRoomHistory


def finish_period(period, at):
    period.ended_at = at
    period.save(update_fields=["ended_at"])


@transaction.atomic
def register_reader(*, room, at=None, **data):
    reader = Reader.objects.create(**data)
    ReaderRoomHistory.objects.create(
        reader=reader, room=room, started_at=at or timezone.now(),
        start_reason=ReaderRoomHistory.Reason.REGISTRATION,
    )
    return reader


@transaction.atomic
def receive_copy(*, room, at=None, **data):
    at = at or timezone.now()
    copy = BookCopy.objects.create(received_at=at, **data)
    CopyRoomHistory.objects.create(copy=copy, room=room, started_at=at)
    return copy


@transaction.atomic
def change_reader_room(reader_id, room, *, register=False, at=None):
    reader = get_object_or_404(Reader.objects.select_for_update(), pk=reader_id)
    current = reader.room_periods.filter(ended_at__isnull=True).first()
    at = at or timezone.now()
    if register:
        if current:
            raise ValidationError("Читатель уже зарегистрирован.")
        reader.last_reregistered_at = None
        reader.save(update_fields=["last_reregistered_at"])
        reason = ReaderRoomHistory.Reason.REGISTRATION
    else:
        if not current:
            raise ValidationError("Сначала запишите читателя в библиотеку.")
        if current.room_id == room.pk:
            raise ValidationError({"room": "Читатель уже закреплён за этим залом."})
        finish_period(current, at)
        reason = ReaderRoomHistory.Reason.TRANSFER
    ReaderRoomHistory.objects.create(reader=reader, room=room, started_at=at, start_reason=reason)
    return reader


@transaction.atomic
def exclude_reader(reader_id, *, at=None):
    reader = get_object_or_404(Reader.objects.select_for_update(), pk=reader_id)
    current = reader.room_periods.filter(ended_at__isnull=True).first()
    if not current:
        raise ValidationError("Читатель уже исключён.")
    finish_period(current, at or timezone.now())


@transaction.atomic
def reregister_reader(reader_id, card_number):
    reader = get_object_or_404(Reader.objects.select_for_update(), pk=reader_id)
    if not reader.room_periods.filter(ended_at__isnull=True).exists():
        raise ValidationError("Читатель не зарегистрирован.")
    if reader.card_number == card_number:
        raise ValidationError({"card_number": "Укажите новый номер билета."})
    reader.card_number = card_number
    reader.last_reregistered_at = timezone.now()
    try:
        reader.save(update_fields=["card_number", "last_reregistered_at"])
    except IntegrityError as error:
        raise ValidationError({"card_number": "Этот номер уже занят."}) from error
    return reader


@transaction.atomic
def exclude_expired_readers():
    now = timezone.now()
    cutoff = timezone.localtime(now) - relativedelta(years=1)
    active = ReaderRoomHistory.objects.filter(ended_at__isnull=True)
    readers = list(Reader.objects.select_for_update().filter(
        pk__in=Subquery(active.values("reader_id")),
    ).order_by("pk"))
    if not readers:
        return []
    reader_ids = [reader.pk for reader in readers]
    last_registrations = dict(ReaderRoomHistory.objects.filter(
        reader_id__in=reader_ids,
        start_reason=ReaderRoomHistory.Reason.REGISTRATION,
    ).values("reader_id").annotate(latest=Max("started_at")).values_list("reader_id", "latest"))
    expired = [
        reader.pk for reader in readers
        if reader.pk in last_registrations
        and (reader.last_reregistered_at or last_registrations[reader.pk]) < cutoff
    ]
    active.filter(reader_id__in=expired).update(ended_at=now)
    return expired


@transaction.atomic
def move_copy(copy_id, room, *, at=None):
    copy = get_object_or_404(BookCopy.objects.select_for_update(), pk=copy_id)
    current = copy.room_periods.filter(ended_at__isnull=True).first()
    if copy.written_off_at or not current:
        raise ValidationError("Экземпляр не находится в действующем фонде.")
    if current.room_id == room.pk:
        raise ValidationError({"room": "Экземпляр уже закреплён за этим залом."})
    at = at or timezone.now()
    finish_period(current, at)
    CopyRoomHistory.objects.create(copy=copy, room=room, started_at=at)
    return copy


@transaction.atomic
def write_off_copy(copy_id, reason, *, lost=False, at=None):
    copy = get_object_or_404(BookCopy.objects.select_for_update(), pk=copy_id)
    current = copy.room_periods.filter(ended_at__isnull=True).first()
    if copy.written_off_at or not current:
        raise ValidationError("Экземпляр уже списан или не размещён в фонде.")
    loan = copy.loans.select_for_update().filter(closed_at__isnull=True).first()
    if loan and not lost:
        raise ValidationError("Сначала оформите возврат экземпляра или укажите утрату.")
    at = at or timezone.now()
    if loan:
        loan.closed_at = at
        loan.close_reason = Loan.Reason.LOST
        loan.save(update_fields=["closed_at", "close_reason"])
    finish_period(current, at)
    copy.written_off_at = at
    copy.write_off_reason = reason
    copy.save(update_fields=["written_off_at", "write_off_reason"])
    return copy


@transaction.atomic
def issue_loan(*, reader, copy, at=None):
    reader = get_object_or_404(Reader.objects.select_for_update(), pk=reader.pk)
    copy = get_object_or_404(BookCopy.objects.select_for_update(), pk=copy.pk)
    if not reader.room_periods.filter(ended_at__isnull=True).exists():
        raise ValidationError({"reader": "Читатель не зарегистрирован."})
    if copy.written_off_at or not copy.room_periods.filter(ended_at__isnull=True).exists():
        raise ValidationError({"copy": "Экземпляр не находится в действующем фонде."})
    if copy.loans.filter(closed_at__isnull=True).exists():
        raise ValidationError({"copy": "Экземпляр уже выдан."})
    return Loan.objects.create(reader=reader, copy=copy, issued_at=at or timezone.now())


@transaction.atomic
def return_loan(loan_id, *, at=None):
    loan = get_object_or_404(Loan.objects.select_for_update(), pk=loan_id)
    if loan.closed_at:
        raise ValidationError("Выдача уже закрыта.")
    loan.closed_at = at or timezone.now()
    loan.close_reason = Loan.Reason.RETURNED
    loan.save(update_fields=["closed_at", "close_reason"])
    return loan
