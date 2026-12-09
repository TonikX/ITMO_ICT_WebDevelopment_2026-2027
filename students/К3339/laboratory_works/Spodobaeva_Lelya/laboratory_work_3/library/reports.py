from bisect import bisect_right
from datetime import date, datetime, time, timedelta

from dateutil.relativedelta import relativedelta
from django.db.models import Count, Exists, OuterRef, Q
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import BookCopy, CopyRoomHistory, Loan, Reader, ReaderRoomHistory, ReadingRoom


def registered_readers():
    return Reader.objects.filter(Exists(ReaderRoomHistory.objects.filter(
        reader_id=OuterRef("pk"), ended_at__isnull=True,
    )))


def overdue_loans():
    cutoff = timezone.localtime() - relativedelta(months=1)
    return Loan.objects.filter(closed_at__isnull=True, issued_at__lt=cutoff)


def rare_book_loans():
    copies = BookCopy.objects.filter(
        Exists(CopyRoomHistory.objects.filter(copy_id=OuterRef("pk"), ended_at__isnull=True)),
        book_id=OuterRef("copy__book_id"), written_off_at__isnull=True,
    ).order_by().values("book_id").annotate(total=Count("pk"))
    return Loan.objects.filter(Exists(copies.filter(total__lte=2)), closed_at__isnull=True)


def under_twenty():
    today = timezone.localdate()
    cutoff = today - relativedelta(years=20)
    return registered_readers().exclude(birth_date__lte=cutoff).count()


def education_statistics():
    categories = [value for value, label in Reader.Education.choices]
    counts = registered_readers().aggregate(
        total=Count("pk"),
        degree=Count("pk", filter=Q(has_degree=True)),
        **{value: Count("pk", filter=Q(education=value)) for value in categories},
    )
    total = counts.pop("total")
    return {"total": total, "categories": {
        name: {"count": count, "percent": round(100 * count / total, 2) if total else 0.0}
        for name, count in counts.items()
    }}


def midnight(day):
    return timezone.make_aware(datetime.combine(day, time.min))


def counts_by_day(history, start, boundaries, room_ids):
    changes = {room_id: [0] * (len(boundaries) + 1) for room_id in room_ids}
    periods = history.objects.filter(started_at__lt=boundaries[-1]).filter(
        Q(ended_at__isnull=True) | Q(ended_at__gte=start),
    ).order_by().values_list("room_id", "started_at", "ended_at")
    for room_id, started_at, ended_at in periods.iterator():
        first = bisect_right(boundaries, started_at)
        last = bisect_right(boundaries, ended_at) if ended_at else len(boundaries)
        if first < last:
            changes[room_id][first] += 1
            changes[room_id][last] -= 1
    totals = {room_id: 0 for room_id in room_ids}
    for index in range(len(boundaries)):
        for room_id in totals:
            totals[room_id] += changes[room_id][index]
        yield totals.copy()


def monthly_report(year, month):
    first_day = date(year, month, 1)
    next_month = first_day + relativedelta(months=1)
    now = timezone.localtime()
    if first_day > now.date():
        raise ValidationError({"month": "Отчёт за будущий месяц недоступен."})
    stop = min(next_month, now.date() + timedelta(days=1))
    days = [first_day + timedelta(days=i) for i in range((stop - first_day).days)]
    boundaries = [min(now, midnight(day + timedelta(days=1))) for day in days]
    start = midnight(first_day)

    rooms = list(ReadingRoom.objects.values("id", "room_number", "name"))
    room_ids = [room["id"] for room in rooms]
    reader_counts = counts_by_day(ReaderRoomHistory, start, boundaries, room_ids)
    copy_counts = counts_by_day(CopyRoomHistory, start, boundaries, room_ids)
    daily = []
    for day, readers, copies in zip(days, reader_counts, copy_counts):
        daily.append({
            "date": day.isoformat(),
            "complete": day < now.date(),
            "readers": sum(readers.values()),
            "copies": sum(copies.values()),
            "rooms": [{
                "room_id": room_id, "readers": readers[room_id], "copies": copies[room_id],
            } for room_id in room_ids],
        })
    registrations = ReaderRoomHistory.objects.filter(
        start_reason=ReaderRoomHistory.Reason.REGISTRATION,
        started_at__gte=start, started_at__lt=boundaries[-1],
    ).order_by()
    by_room = dict(registrations.values("room_id").annotate(
        total=Count("reader_id", distinct=True),
    ).values_list("room_id", "total"))
    return {
        "year": year,
        "month": month,
        "rooms": rooms,
        "days": daily,
        "registrations": {
            "total": registrations.values("reader_id").distinct().count(),
            "rooms": [{"room_id": room_id, "readers": by_room.get(room_id, 0)} for room_id in room_ids],
        },
    }
