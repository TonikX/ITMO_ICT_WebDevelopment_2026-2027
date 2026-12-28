from collections import Counter, defaultdict
from datetime import timedelta

from dateutil.relativedelta import relativedelta
from django.db import transaction
from django.db.models import Count, Max, Q
from django.utils import timezone

from .models import Book, CopyHallPeriod, Loan, Reader, ReaderHallPeriod, ReadingHall


def active_readers():
    return Reader.objects.filter(periods__isnull=False, periods__ended_at__isnull=True)


def expired_readers():
    cutoff = timezone.localtime() - relativedelta(years=1)
    registration = Q(periods__entry_reason=ReaderHallPeriod.Entry.REGISTRATION)
    return (
        Reader.objects.annotate(last_registration=Max("periods__started_at", filter=registration))
        .filter(pk__in=active_readers(), last_registration__lt=cutoff)
        .filter(Q(last_renewed_at__isnull=True) | Q(last_renewed_at__lt=cutoff))
    )


@transaction.atomic
def exclude_expired():
    # После блокировки ещё раз проверяем, не обновился ли билет.
    candidates = Reader.objects.filter(pk__in=expired_readers()).order_by("pk")
    ids = list(candidates.select_for_update().values_list("pk", flat=True))
    periods = ReaderHallPeriod.objects.filter(
        reader_id__in=ids, reader__in=expired_readers(), ended_at__isnull=True
    )
    return periods.update(ended_at=timezone.now())


def open_loans():
    return Loan.objects.filter(closed_at__isnull=True).select_related(
        "reader", "copy__book"
    ).order_by("issued_at", "pk")


def overdue_loans():
    return open_loans().filter(issued_at__lt=timezone.localtime() - relativedelta(months=1))


def rare_loans():
    small_stock = (
        Book.objects.filter(copies__periods__isnull=False, copies__periods__ended_at__isnull=True)
        .annotate(stock=Count("copies", distinct=True))
        .filter(stock__range=(1, 2))
    )
    return open_loans().filter(copy__book__in=small_stock)


def reader_statistics():
    birthday = timezone.localdate() - relativedelta(years=20)
    counts = active_readers().aggregate(
        total=Count("id"),
        under_20=Count("id", filter=Q(birth_date__gt=birthday)),
        degree=Count("id", filter=Q(has_academic_degree=True)),
        **{level: Count("id", filter=Q(education_level=level)) for level in Reader.Education.values},
    )
    total = counts["total"]

    def percent(key):
        return round(counts[key] * 100 / total, 2) if total else 0.0

    return {
        "total": total,
        "under_20": counts["under_20"],
        "education_percent": {level: percent(level) for level in Reader.Education.values},
        "degree_percent": percent("degree"),
    }


def daily_changes(periods, first, stop):
    # За день добавляем начавшиеся периоды и вычитаем завершённые.
    changes = defaultdict(Counter)
    rows = periods.filter(started_at__date__lt=stop).filter(
        Q(ended_at__isnull=True) | Q(ended_at__date__gte=first)
    )
    for hall, start, end in rows.values_list("hall_id", "started_at", "ended_at"):
        changes[max(first, timezone.localdate(start))][hall] += 1
        if end:
            changes[timezone.localdate(end)][hall] -= 1
    return changes


def monthly_report(first):
    stop = min(first + relativedelta(months=1), timezone.localdate() + timedelta(days=1))
    halls = list(ReadingHall.objects.order_by("pk").values("id", "number", "name"))
    copies = daily_changes(CopyHallPeriod.objects, first, stop)
    readers = daily_changes(ReaderHallPeriod.objects, first, stop)
    registrations = ReaderHallPeriod.objects.filter(
        entry_reason=ReaderHallPeriod.Entry.REGISTRATION,
        started_at__date__gte=first, started_at__date__lt=stop,
    )
    new_by_hall = dict(registrations.values("hall_id").annotate(
        registered=Count("reader_id", distinct=True)
    ).values_list("hall_id", "registered"))
    stock = Counter()
    members = Counter()
    days = []
    day = first
    while day < stop:
        stock.update(copies[day])
        members.update(readers[day])
        days.append({
            "date": day.isoformat(),
            "halls": [
                {"hall": h["id"], "copies": stock[h["id"]], "readers": members[h["id"]]}
                for h in halls
            ],
            "total": {"copies": sum(stock.values()), "readers": sum(members.values())},
        })
        day += timedelta(days=1)
    return {
        "month": first.strftime("%Y-%m"),
        "halls": [{**h, "registered": new_by_hall.get(h["id"], 0)} for h in halls],
        "registered": registrations.values("reader_id").distinct().count(),
        "days": days,
    }
