"""Операции, которые меняют сразу несколько таблиц."""
from dateutil.relativedelta import relativedelta
from django.db import transaction
from django.db.models.functions import Coalesce
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import BookCopy, BookLoan, CopyPlacement, Reader, ReaderPlacement


@transaction.atomic
def register_reader(hall, **fields):
    reader = Reader.objects.create(registered_at=timezone.now(), **fields)
    ReaderPlacement.objects.create(reader=reader, hall=hall, started_at=reader.registered_at)
    return reader


@transaction.atomic
def acquire_copy(hall, **fields):
    copy = BookCopy.objects.create(acquired_at=timezone.now(), **fields)
    CopyPlacement.objects.create(copy=copy, hall=hall, started_at=copy.acquired_at)
    return copy


def active_reader(pk):
    reader = Reader.objects.select_for_update().get(pk=pk)
    if reader.excluded_at:
        raise ValidationError("Читатель выписан из библиотеки.")
    return reader


def active_copy(pk):
    copy = BookCopy.objects.select_for_update().get(pk=pk)
    if copy.written_off_at:
        raise ValidationError("Экземпляр уже списан.")
    return copy


@transaction.atomic
def transfer(obj, hall):
    if isinstance(obj, Reader):
        obj = active_reader(obj.pk)
    else:
        obj = active_copy(obj.pk)
    current = obj.placements.get(ended_at=None)
    if current.hall_id == hall.pk:
        raise ValidationError("Это уже текущий зал.")
    current.ended_at = timezone.now()
    current.save(update_fields=["ended_at"])
    obj.placements.create(hall=hall, started_at=current.ended_at)
    return obj


@transaction.atomic
def reregister(pk, ticket_number=None):
    reader = active_reader(pk)
    if ticket_number:
        if Reader.objects.exclude(pk=pk).filter(ticket_number=ticket_number).exists():
            raise ValidationError({"ticket_number": "Этот билет уже занят."})
        reader.ticket_number = ticket_number
    reader.last_reregistered_at = timezone.now()
    reader.save(update_fields=["last_reregistered_at", "ticket_number"])
    return reader


def expired_readers(now):
    cutoff = timezone.localtime(now) - relativedelta(years=1)
    return Reader.objects.filter(excluded_at=None).annotate(
        renewed=Coalesce("last_reregistered_at", "registered_at")
    ).filter(renewed__lt=cutoff)


@transaction.atomic
def exclude(pk):
    reader = active_reader(pk)
    reader.excluded_at = timezone.now()
    reader.placements.filter(ended_at=None).update(ended_at=reader.excluded_at)
    reader.save(update_fields=["excluded_at"])
    return reader


@transaction.atomic
def exclude_expired():
    readers = expired_readers(timezone.now()).select_for_update().order_by("pk")
    ids = list(readers.values_list("pk", flat=True))
    now = timezone.now()
    ReaderPlacement.objects.filter(reader_id__in=ids, ended_at=None).update(ended_at=now)
    Reader.objects.filter(pk__in=ids).update(excluded_at=now)
    return ids


@transaction.atomic
def issue(copy, reader):
    reader = active_reader(reader.pk)
    copy = active_copy(copy.pk)
    if copy.loans.filter(closed_at=None).exists():
        raise ValidationError("Экземпляр уже выдан.")
    return BookLoan.objects.create(reader=reader, copy=copy, issued_at=timezone.now())


def close(loan, reason, now):
    loan.closed_at = now
    loan.close_reason = reason
    if reason == BookLoan.Reason.RETURNED:
        loan.returned_at = now
    loan.save(update_fields=["closed_at", "close_reason", "returned_at"])


def retire(copy, reason, now):
    copy.written_off_at = now
    copy.write_off_reason = reason
    copy.save(update_fields=["written_off_at", "write_off_reason"])
    copy.placements.filter(ended_at=None).update(ended_at=now)


@transaction.atomic
def finish_loan(loan, lost=False):
    copy = active_copy(loan.copy_id)
    loan = BookLoan.objects.select_for_update().get(pk=loan.pk)
    if loan.closed_at:
        raise ValidationError("Выдача уже закрыта.")
    now = timezone.now()
    if lost:
        close(loan, BookLoan.Reason.LOST, now)
        retire(copy, "Утеря", now)
    else:
        close(loan, BookLoan.Reason.RETURNED, now)
    return loan


@transaction.atomic
def write_off(pk, reason):
    copy = active_copy(pk)
    loan = copy.loans.filter(closed_at=None).first()
    now = timezone.now()
    if loan:
        close(loan, BookLoan.Reason.WRITTEN_OFF, now)
    retire(copy, reason, now)
    return copy
