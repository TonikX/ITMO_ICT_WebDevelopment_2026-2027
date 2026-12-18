from collections import Counter
from datetime import datetime, timedelta

from dateutil.relativedelta import relativedelta
from django.db.models import Count, OuterRef, Q, Subquery
from django.utils import timezone

from .models import Book, BookLoan, CopyPlacement, Reader, ReaderPlacement, ReadingHall


def overdue_readers():
    cutoff = timezone.localtime() - relativedelta(months=1)
    return Reader.objects.filter(loans__closed_at=None, loans__issued_at__lt=cutoff).distinct()


def rare_loans():
    books = Book.objects.annotate(
        stock=Count("copies", filter=Q(copies__written_off_at=None))
    ).filter(stock__range=(1, 2))
    return BookLoan.objects.filter(closed_at=None, copy__book__in=books).select_related(
        "reader", "copy__book"
    )


def under_twenty():
    cutoff = timezone.localdate() - relativedelta(years=20)
    return Reader.objects.filter(excluded_at=None, birth_date__gt=cutoff).count()


def education():
    counts = Reader.objects.filter(excluded_at=None).aggregate(
        total=Count("id"), academic_degree=Count("academic_degree"),
        **{key: Count("id", filter=Q(education=key)) for key in Reader.Education.values}
    )
    total = counts.pop("total")
    return {"total": total, "percent": {
        key: round(count * 100 / total, 2) if total else 0 for key, count in counts.items()
    }}


def daily_changes(model, start, end):
    changes = Counter()
    periods = model.objects.filter(started_at__lt=end).filter(
        Q(ended_at=None) | Q(ended_at__gt=start)
    ).values_list("hall_id", "started_at", "ended_at")
    for hall, begin, finish in periods.iterator():
        changes[timezone.localdate(max(begin, start)), hall] += 1
        if finish and finish < end:
            changes[timezone.localdate(finish), hall] -= 1
    return changes


def monthly(year, month):
    start = timezone.make_aware(datetime(year, month, 1))
    end = start + relativedelta(months=1)
    halls = list(ReadingHall.objects.order_by("id").values("id", "hall_number", "name"))
    copies = daily_changes(CopyPlacement, start, end)
    readers = daily_changes(ReaderPlacement, start, end)
    first = ReaderPlacement.objects.filter(reader=OuterRef("pk")).order_by("started_at")
    registrations = Reader.objects.filter(registered_at__gte=start, registered_at__lt=end)
    new = Counter(registrations.annotate(
        first_hall=Subquery(first.values("hall_id")[:1])
    ).values_list("first_hall", flat=True))
    for hall in halls:
        hall["new_readers"] = new[hall["id"]]

    days = []
    stock, members = Counter(), Counter()
    day = start.date()
    while day < end.date():
        rows = []
        for hall in halls:
            pk = hall["id"]
            stock[pk] += copies[day, pk]
            members[pk] += readers[day, pk]
            rows.append({"hall": pk, "copies": stock[pk], "readers": members[pk]})
        days.append({"date": day, "halls": rows, "total": {
            "copies": sum(stock.values()), "readers": sum(members.values())
        }})
        day += timedelta(days=1)
    return {"year": year, "month": month, "halls": halls,
            "new_readers": sum(new.values()), "days": days}
