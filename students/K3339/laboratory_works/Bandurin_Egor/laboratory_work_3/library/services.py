from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import BookCopy, CopyHallPeriod, Loan, Reader, ReaderHallPeriod


def current_period(item):
    period = item.periods.filter(ended_at__isnull=True).first()
    if period is None:
        raise ValidationError("Нет действующего закрепления за залом.")
    return period


@transaction.atomic
def register_reader(hall, **fields):
    reader = Reader.objects.create(**fields)
    ReaderHallPeriod.objects.create(
        reader=reader, hall=hall, entry_reason=ReaderHallPeriod.Entry.REGISTRATION
    )
    return reader


@transaction.atomic
def accept_copy(hall, **fields):
    copy = BookCopy.objects.create(**fields)
    CopyHallPeriod.objects.create(copy=copy, hall=hall)
    return copy


@transaction.atomic
def move_reader(reader, hall, *, registration=False):
    reader = Reader.objects.select_for_update().get(pk=reader.pk)
    now = timezone.now()
    reason = ReaderHallPeriod.Entry.REGISTRATION
    if registration:
        if reader.periods.filter(ended_at__isnull=True).exists():
            raise ValidationError("Читатель уже записан в библиотеку.")
    else:
        period = current_period(reader)
        if period.hall_id == hall.id:
            raise ValidationError("Читатель уже закреплён за этим залом.")
        period.ended_at = now
        period.save(update_fields=["ended_at"])
        reason = ReaderHallPeriod.Entry.TRANSFER
    return ReaderHallPeriod.objects.create(
        reader=reader, hall=hall, started_at=now, entry_reason=reason
    )


@transaction.atomic
def deregister(reader):
    reader = Reader.objects.select_for_update().get(pk=reader.pk)
    period = current_period(reader)
    period.ended_at = timezone.now()
    period.save(update_fields=["ended_at"])
    return period


@transaction.atomic
def renew(reader, ticket_number):
    reader = Reader.objects.select_for_update().get(pk=reader.pk)
    current_period(reader)
    if Reader.objects.exclude(pk=reader.pk).filter(ticket_number=ticket_number).exists():
        raise ValidationError({"ticket_number": "Этот номер уже занят."})
    reader.ticket_number = ticket_number
    reader.last_renewed_at = timezone.now()
    reader.save(update_fields=["ticket_number", "last_renewed_at"])
    return reader


@transaction.atomic
def move_copy(copy, hall):
    copy = BookCopy.objects.select_for_update().get(pk=copy.pk)
    period = current_period(copy)
    if period.hall_id == hall.id:
        raise ValidationError("Экземпляр уже числится в этом зале.")
    now = timezone.now()
    period.ended_at = now
    period.end_reason = CopyHallPeriod.End.TRANSFER
    period.save(update_fields=["ended_at", "end_reason"])
    return CopyHallPeriod.objects.create(copy=copy, hall=hall, started_at=now)


@transaction.atomic
def withdraw(copy, reason):
    copy = BookCopy.objects.select_for_update().get(pk=copy.pk)
    period = current_period(copy)
    loan = copy.loans.select_for_update().filter(closed_at__isnull=True).first()
    now = timezone.now()
    if loan:
        if reason != CopyHallPeriod.End.LOST:
            raise ValidationError("Сначала оформите возврат экземпляра.")
        loan.closed_at = now
        loan.close_reason = Loan.Close.LOST
        loan.save(update_fields=["closed_at", "close_reason"])
    period.ended_at = now
    period.end_reason = reason
    period.save(update_fields=["ended_at", "end_reason"])
    return period


@transaction.atomic
def issue(reader, copy):
    reader = Reader.objects.select_for_update().get(pk=reader.pk)
    copy = BookCopy.objects.select_for_update().get(pk=copy.pk)
    current_period(reader)
    current_period(copy)
    if copy.loans.filter(closed_at__isnull=True).exists():
        raise ValidationError({"copy": "Экземпляр уже выдан."})
    return Loan.objects.create(reader=reader, copy=copy)


@transaction.atomic
def return_copy(loan):
    loan = Loan.objects.select_for_update().get(pk=loan.pk)
    if loan.closed_at is not None:
        raise ValidationError("Выдача уже закрыта.")
    loan.closed_at = timezone.now()
    loan.close_reason = Loan.Close.RETURNED
    loan.save(update_fields=["closed_at", "close_reason"])
    return loan
