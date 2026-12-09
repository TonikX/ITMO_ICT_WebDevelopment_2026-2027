from calendar import monthrange

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import (
    BookCopy,
    BookLoan,
    Reader,
    BookCopyEvent,
    ReaderEvent,
)


def subtract_months(value, months):
    month_index = value.year * 12 + value.month - 1
    month_index -= months

    year, month = divmod(month_index, 12)
    month += 1

    day = min(
        value.day,
        monthrange(year, month)[1]
    )

    return value.replace(
        year=year,
        month=month,
        day=day
    )


def get_locked_copy(copy_id):
    return BookCopy.objects.select_for_update().get(
        pk=copy_id
    )


def get_locked_reader(reader_id):
    return Reader.objects.select_for_update().get(
        pk=reader_id
    )


def has_active_loan(copy):
    return BookLoan.objects.filter(
        book_copy=copy,
        closed_at__isnull=True
    ).exists()


def ensure_copy_in_fund(copy):
    if copy.written_off_at is not None:
        raise ValidationError(
            'Экземпляр списан из библиотечного фонда.'
        )


def ensure_reader_active(reader):
    if not reader.is_active:
        raise ValidationError(
            'Читатель исключён из библиотеки.'
        )

@transaction.atomic
def receive_book_copy(*, book, hall, inventory_number):

    now = timezone.now()

    copy = BookCopy.objects.create(
        book=book,
        hall=hall,
        inventory_number=inventory_number,
        received_at=timezone.localdate(now)
    )

    BookCopyEvent.objects.create(
        book_copy=copy,
        from_hall=None,
        to_hall=hall,
        event_type='received',
        event_date=now
    )

    return copy


@transaction.atomic
def transfer_book_copy(*, copy_id, new_hall):

    copy = get_locked_copy(copy_id)

    ensure_copy_in_fund(copy)

    if copy.hall_id == new_hall.pk:
        raise ValidationError(
            'Экземпляр уже находится в этом зале.'
        )

    if has_active_loan(copy):
        raise ValidationError(
            'Нельзя переместить выданный экземпляр.'
        )

    old_hall_id = copy.hall_id

    copy.hall = new_hall
    copy.save(update_fields=['hall'])

    BookCopyEvent.objects.create(
        book_copy=copy,
        from_hall_id=old_hall_id,
        to_hall=new_hall,
        event_type='transferred'
    )

    return copy


@transaction.atomic
def write_off_book_copy(*, copy_id, reason):

    copy = get_locked_copy(copy_id)

    ensure_copy_in_fund(copy)

    reason = reason.strip()

    if not reason:
        raise ValidationError(
            'Необходимо указать причину списания.'
        )

    if len(reason) > 300:
        raise ValidationError(
            'Причина списания слишком длинная.'
        )

    if has_active_loan(copy):
        raise ValidationError(
            'Сначала необходимо завершить активную выдачу.'
        )

    now = timezone.now()

    copy.written_off_at = timezone.localdate(now)
    copy.write_off_reason = reason

    copy.save(
        update_fields=[
            'written_off_at',
            'write_off_reason'
        ]
    )

    BookCopyEvent.objects.create(
        book_copy=copy,
        from_hall_id=copy.hall_id,
        to_hall=None,
        event_type='written_off',
        event_date=now
    )

    return copy


@transaction.atomic
def register_reader(**data):

    now = timezone.now()

    data.pop('is_active', None)
    data.pop('deactivated_at', None)
    data.pop('registered_at', None)
    data.pop('re_registered_at', None)

    reader = Reader.objects.create(
        **data,
        is_active=True
    )

    ReaderEvent.objects.create(
        reader=reader,
        from_hall=None,
        to_hall_id=reader.hall_id,
        event_type='registered',
        event_date=now
    )

    return reader


@transaction.atomic
def transfer_reader(*, reader_id, new_hall):

    reader = get_locked_reader(reader_id)

    ensure_reader_active(reader)

    if reader.hall_id == new_hall.pk:
        raise ValidationError(
            'Читатель уже закреплён за этим залом.'
        )

    old_hall_id = reader.hall_id

    reader.hall = new_hall
    reader.save(update_fields=['hall'])

    ReaderEvent.objects.create(
        reader=reader,
        from_hall_id=old_hall_id,
        to_hall=new_hall,
        event_type='transferred'
    )

    return reader


@transaction.atomic
def reregister_reader(
    *,
    reader_id,
    new_ticket_number=None
):

    reader = get_locked_reader(reader_id)

    ensure_reader_active(reader)

    now = timezone.now()

    reader.re_registered_at = timezone.localdate(now)

    fields = ['re_registered_at']

    if new_ticket_number is not None:

        new_ticket_number = new_ticket_number.strip()

        if not new_ticket_number:
            raise ValidationError(
                'Номер читательского билета не может быть пустым.'
            )

        if len(new_ticket_number) > 30:
            raise ValidationError(
                'Номер читательского билета слишком длинный.'
            )

        exists = Reader.objects.filter(
            ticket_number=new_ticket_number
        ).exclude(
            pk=reader.pk
        ).exists()

        if exists:
            raise ValidationError(
                'Такой номер читательского билета уже существует.'
            )

        reader.ticket_number = new_ticket_number
        fields.append('ticket_number')

    reader.save(update_fields=fields)

    ReaderEvent.objects.create(
        reader=reader,
        from_hall_id=reader.hall_id,
        to_hall_id=reader.hall_id,
        event_type='reregistered',
        event_date=now
    )

    return reader


@transaction.atomic
def deactivate_reader(*, reader_id):

    reader = get_locked_reader(reader_id)

    ensure_reader_active(reader)

    now = timezone.now()

    reader.is_active = False
    reader.deactivated_at = timezone.localdate(now)

    reader.save(
        update_fields=[
            'is_active',
            'deactivated_at'
        ]
    )

    ReaderEvent.objects.create(
        reader=reader,
        from_hall_id=reader.hall_id,
        to_hall=None,
        event_type='deactivated',
        event_date=now
    )

    return reader


@transaction.atomic
def deactivate_old_readers():

    today = timezone.localdate()

    threshold = subtract_months(today, 12)

    readers = list(
        Reader.objects.select_for_update()
        .filter(
            registered_at__lt=threshold,
            re_registered_at__isnull=True,
            is_active=True
        )
        .order_by('pk')
    )

    for reader in readers:
        deactivate_reader(
            reader_id=reader.pk
        )

    return len(readers)

@transaction.atomic
def reactivate_reader(
    *,
    reader_id,
    new_hall=None,
    new_ticket_number=None
):

    reader = get_locked_reader(reader_id)

    if reader.is_active:
        raise ValidationError(
            'Читатель уже состоит в библиотеке.'
        )

    now = timezone.now()

    if new_hall is not None:
        reader.hall = new_hall

    if new_ticket_number is not None:

        new_ticket_number = new_ticket_number.strip()

        if not new_ticket_number:
            raise ValidationError(
                'Номер читательского билета '
                'не может быть пустым.'
            )

        if len(new_ticket_number) > 30:
            raise ValidationError(
                'Номер читательского билета '
                'слишком длинный.'
            )

        exists = Reader.objects.filter(
            ticket_number=new_ticket_number
        ).exclude(
            pk=reader.pk
        ).exists()

        if exists:
            raise ValidationError(
                'Такой номер читательского '
                'билета уже существует.'
            )

        reader.ticket_number = new_ticket_number

    reader.is_active = True
    reader.deactivated_at = None
    reader.re_registered_at = timezone.localdate(now)

    reader.save(
        update_fields=[
            'hall',
            'ticket_number',
            'is_active',
            'deactivated_at',
            're_registered_at',
        ]
    )

    ReaderEvent.objects.create(
        reader=reader,
        from_hall=None,
        to_hall_id=reader.hall_id,
        event_type='registered',
        event_date=now
    )

    return reader

@transaction.atomic
def renumber_book_copy(*, copy_id, inventory_number):
    copy = get_locked_copy(copy_id)
    ensure_copy_in_fund(copy)
    copy.inventory_number = inventory_number
    copy.save(update_fields=['inventory_number'])
    return copy


@transaction.atomic
def issue_book_copy(*, copy_id, reader_id, issue_time=None):

    copy = get_locked_copy(copy_id)
    reader = get_locked_reader(reader_id)

    ensure_copy_in_fund(copy)
    ensure_reader_active(reader)

    if has_active_loan(copy):
        raise ValidationError(
            'Этот экземпляр уже выдан.'
        )

    now = timezone.now()
    if issue_time is not None:
        if issue_time > now:
            raise ValidationError({'issue_time': 'Дата выдачи находится в будущем.'})
        copy_changed = copy.events.filter(event_date__gt=issue_time).exists()
        reader_changed = reader.events.filter(event_date__gt=issue_time).exists()
        overlaps = copy.loans.filter(closed_at__gt=issue_time).exists()
        issue_day = timezone.localdate(issue_time)
        if (copy_changed or reader_changed or overlaps
                or (copy.received_at and issue_day < copy.received_at)
                or issue_day < reader.registered_at):
            raise ValidationError({
                'issue_time': 'Время выдачи предшествует регистрации, поступлению, предыдущей выдаче или последнему событию.'
            })

    loan = BookLoan.objects.create(
        book_copy=copy,
        reader=reader,
        hall_id=copy.hall_id,
        issued_at=issue_time or now,
        returned_at=None,
        closed_at=None,
        close_reason=''
    )

    return loan

@transaction.atomic
def return_book_copy(*, loan_id):

    copy_id = BookLoan.objects.values_list(
        'book_copy_id',
        flat=True
    ).get(pk=loan_id)

    get_locked_copy(copy_id)

    loan = BookLoan.objects.select_for_update().get(
        pk=loan_id
    )

    if loan.closed_at is not None:
        raise ValidationError(
            'Эта выдача уже завершена.'
        )

    now = timezone.now()

    if now < loan.issued_at:
        raise ValidationError(
            'Дата возврата не может быть раньше даты выдачи.'
        )

    loan.returned_at = now
    loan.closed_at = now
    loan.close_reason = 'returned'

    loan.save(
        update_fields=[
            'returned_at',
            'closed_at',
            'close_reason'
        ]
    )

    return loan

@transaction.atomic
def mark_book_copy_lost(*, loan_id):

    copy_id = BookLoan.objects.values_list(
        'book_copy_id',
        flat=True
    ).get(pk=loan_id)

    copy = get_locked_copy(copy_id)

    loan = BookLoan.objects.select_for_update().get(
        pk=loan_id
    )

    ensure_copy_in_fund(copy)

    if loan.closed_at is not None:
        raise ValidationError(
            'Эта выдача уже завершена.'
        )

    now = timezone.now()

    if now < loan.issued_at:
        raise ValidationError(
            'Дата завершения не может быть раньше даты выдачи.'
        )

    loan.closed_at = now
    loan.returned_at = None
    loan.close_reason = 'lost'

    loan.save(
        update_fields=[
            'closed_at',
            'returned_at',
            'close_reason'
        ]
    )

    copy.written_off_at = timezone.localdate(now)
    copy.write_off_reason = 'Утрачен читателем'

    copy.save(
        update_fields=[
            'written_off_at',
            'write_off_reason'
        ]
    )

    BookCopyEvent.objects.create(
        book_copy=copy,
        from_hall_id=copy.hall_id,
        to_hall=None,
        event_type='written_off',
        event_date=now
    )

    return loan
