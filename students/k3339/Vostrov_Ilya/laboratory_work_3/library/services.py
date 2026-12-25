from collections import Counter, defaultdict
from calendar import monthrange
from datetime import date, timedelta, datetime, time
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from .models import Book, Reader, ReaderHallPeriod, Hall, StockMovement, Loan


def months_ago(day, months):
    # Календарный месяц, а не фиксированные 30 дней.
    y, m = divmod(day.year * 12 + day.month - 1 - months, 12)
    return date(y, m + 1, min(day.day, monthrange(y, m + 1)[1]))


def stock(book=None, hall=None, before=None):
    qs = StockMovement.objects.all()
    if book is not None:
        qs = qs.filter(book=book)
    if before is not None:
        qs = qs.filter(event_at__lt=before)
    incoming = qs.filter(to_hall=hall) if hall is not None else qs.filter(to_hall__isnull=False)
    outgoing = qs.filter(from_hall=hall) if hall is not None else qs.filter(from_hall__isnull=False)
    return (incoming.aggregate(n=Sum('quantity'))['n'] or 0) - (outgoing.aggregate(n=Sum('quantity'))['n'] or 0)


def active_periods(before=None):
    if before is None:
        return ReaderHallPeriod.objects.filter(end_at__isnull=True)
    # Состояние на конец дня: начало раньше следующей полуночи, конец не раньше неё.
    return ReaderHallPeriod.objects.filter(start_at__lt=before).filter(Q(end_at__isnull=True)|Q(end_at__gte=before))


def active_readers():
    return Reader.objects.filter(periods__end_at__isnull=True, periods__isnull=False).distinct()


def available(book, hall):
    return stock(book, hall) - Loan.objects.filter(book=book, hall=hall, closed_at__isnull=True).count()


@transaction.atomic
def change_registration(reader, hall=None, reason='transfer'):
    reader = Reader.objects.select_for_update().get(pk=reader.pk)
    current = reader.periods.filter(end_at__isnull=True).first()
    now = timezone.now()
    if reason == 'register' and current:
        raise ValidationError('Читатель уже зарегистрирован.')
    if reason in ('transfer', 'exclude', 'withdraw') and not current:
        raise ValidationError('Читатель не зарегистрирован.')
    if reason == 'transfer' and current.hall_id == hall.pk:
        raise ValidationError('Читатель уже закреплён за этим залом.')
    if reason == 'withdraw' and reader.loans.filter(closed_at__isnull=True).exists():
        raise ValidationError('Сначала закройте активные выдачи.')
    if current:
        current.end_at, current.end_reason = now, reason
        current.save(update_fields=['end_at', 'end_reason'])
    if hall is not None:
        ReaderHallPeriod.objects.create(reader=reader, hall=hall, start_at=now, start_reason=reason)
    if reason == 'register':
        reader.last_confirmed_at = now
        reader.save(update_fields=['last_confirmed_at'])
    return reader


@transaction.atomic
def move_stock(**data):
    book = Book.objects.select_for_update().get(pk=data['book'].pk)
    src, dst = data.get('from_hall'), data.get('to_hall')
    kind, qty = data['event_type'], data['quantity']
    if qty <= 0:
        raise ValidationError('Количество должно быть больше нуля.')
    if kind == 'receive' and (src is not None or dst is None):
        raise ValidationError('При поступлении нужен только to_hall.')
    if kind == 'transfer' and (src is None or dst is None or src == dst):
        raise ValidationError('Для перевода нужны два разных зала.')
    if kind == 'writeoff' and (src is None or dst is not None or not data.get('writeoff_reason', '').strip()):
        raise ValidationError('Для списания нужен исходный зал и причина.')
    if kind != 'writeoff' and data.get('writeoff_reason'):
        raise ValidationError('Причина списания указывается только при списании.')
    if src is not None and available(book, src) < qty:
        raise ValidationError('Недостаточно свободных экземпляров.')
    return StockMovement.objects.create(**data)


@transaction.atomic
def issue(book, reader, hall):
    reader = Reader.objects.select_for_update().get(pk=reader.pk)
    book = Book.objects.select_for_update().get(pk=book.pk)
    if not active_periods().filter(reader=reader, hall=hall).exists():
        raise ValidationError('Читатель должен быть зарегистрирован в этом зале.')
    if available(book, hall) < 1:
        raise ValidationError('Свободных экземпляров нет.')
    return Loan.objects.create(book=book, reader=reader, hall=hall)


@transaction.atomic
def close_loan(loan, reason):
    Book.objects.select_for_update().get(pk=loan.book_id)
    loan = Loan.objects.select_for_update().get(pk=loan.pk)
    if loan.closed_at is not None:
        raise ValidationError('Выдача уже закрыта.')
    loan.closed_at, loan.close_reason = timezone.now(), reason
    loan.save(update_fields=['closed_at', 'close_reason'])
    if reason == 'lost':
        StockMovement.objects.create(book=loan.book, from_hall=loan.hall, quantity=1,
                                     event_type='writeoff', writeoff_reason='Потеря читателем')
    return loan


def midnight(day):
    return timezone.make_aware(datetime.combine(day, time.min))


def monthly_report(year, month):
    days = monthrange(year, month)[1]
    start = date(year, month, 1)
    end = start + timedelta(days=days)
    halls = list(Hall.objects.order_by('hall_number'))
    # События до месяца формируют начальный остаток. События внутри
    # месяца меняют остаток в день операции по московскому времени.
    book_delta = defaultdict(Counter)
    reader_delta = defaultdict(Counter)
    registrations = defaultdict(set)
    cutoff = midnight(end)

    def bucket(timestamp):
        return max(start, timezone.localdate(timestamp))

    movements = StockMovement.objects.filter(event_at__lt=cutoff).values_list(
        'event_at', 'from_hall_id', 'to_hall_id', 'quantity')
    for timestamp, source, target, quantity in movements.iterator():
        changes = book_delta[bucket(timestamp)]
        if source is not None:
            changes[source] -= quantity
        if target is not None:
            changes[target] += quantity

    periods = ReaderHallPeriod.objects.filter(start_at__lt=cutoff).filter(
        Q(end_at__isnull=True) | Q(end_at__gte=midnight(start)))
    for period in periods.iterator():
        reader_delta[bucket(period.start_at)][period.hall_id] += 1
        if period.end_at and period.end_at < cutoff:
            reader_delta[bucket(period.end_at)][period.hall_id] -= 1
        if period.start_reason == 'register' and timezone.localdate(period.start_at) >= start:
            registrations[period.hall_id].add(period.reader_id)

    daily = []
    books, readers = Counter(), Counter()
    for i in range(days):
        day = start + timedelta(days=i)
        books.update(book_delta[day])
        readers.update(reader_delta[day])
        rows = [{'hall_id': h.pk, 'hall_name': h.hall_name,
                 'books': books[h.pk], 'readers': readers[h.pk]} for h in halls]
        daily.append({'date': day.isoformat(), 'halls': rows,
                      'total': {'books': sum(books.values()), 'readers': sum(readers.values())}})
    return {'year': year, 'month': month, 'daily': daily,
            'new_readers': {'halls': [{'hall_id': h.pk, 'hall_name': h.hall_name,
                'count': len(registrations[h.pk])} for h in halls],
                'total': len(set().union(*registrations.values()))}}


def due_date(issued_at):
    day = timezone.localtime(issued_at).date()
    y, m = divmod(day.year * 12 + day.month, 12)
    last = monthrange(y, m + 1)[1]
    d = last if day.day == monthrange(day.year, day.month)[1] else min(day.day, last)
    return day.replace(year=y, month=m + 1, day=d)
