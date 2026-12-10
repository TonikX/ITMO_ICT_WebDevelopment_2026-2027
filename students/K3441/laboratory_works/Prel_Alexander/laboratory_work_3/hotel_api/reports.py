"""Периоды в аналитике и начисления в рублях (не журнал оплаты)."""

from datetime import datetime, time, timedelta, date
from decimal import Decimal
from django.db.models import Q, Count
from django.utils import timezone
from .models import Room, Floor, Stay


def midnight(day):
    return timezone.make_aware(datetime.combine(day, time.min))


def period_stays(start, end):
    """start/end — включительные календарные даты; выезд — исключающий момент."""
    # Проживания регистрируются только по факту. Ограничиваем конец сегодняшним днём.
    end = min(end, timezone.localdate())
    if start > end:
        return Stay.objects.none()
    stays = Stay.objects.filter(check_in__lt=midnight(end + timedelta(days=1)))
    if start == date.min:
        return stays
    return stays.filter(Q(check_out__isnull=True) | Q(check_out__gt=midnight(start)))


def occupied_days(stay, today):
    start = timezone.localtime(stay.check_in).date()
    if stay.check_out:
        checkout = timezone.localtime(stay.check_out)
        stop = checkout.date() + (timedelta(days=1) if checkout.time() != time.min else timedelta())
    else:
        stop = today + timedelta(days=1)
    return start, stop


def billed_days(stay, today):
    """Оплаченные календарные ночи; открытое проживание включает сегодняшний день."""
    start = timezone.localtime(stay.check_in).date()
    if stay.check_out:
        stop = max(start + timedelta(days=1), timezone.localtime(stay.check_out).date())
    else:
        stop = today + timedelta(days=1)
    return start, stop


def quarterly_report(quarter, today=None):
    today = today or timezone.localdate()
    start = date(today.year, (quarter - 1) * 3 + 1, 1)
    stop = date(today.year + 1, 1, 1) if quarter == 4 else date(today.year, quarter * 3 + 1, 1)
    cutoff = min(stop, today + timedelta(days=1))
    buckets = {
        room.pk: {
            "room": room.pk,
            "number": room.number,
            "floor": room.floor.number,
            "clients": set(),
            "stays_count": 0,
            "billed_guest_days": 0,
            "revenue": Decimal("0.00"),
        }
        for room in Room.objects.select_related("floor")
    }
    if cutoff > start:
        for stay in period_stays(start, cutoff - timedelta(days=1)):
            bucket = buckets[stay.room_id]
            bucket["clients"].add(stay.client_id)
            bucket["stays_count"] += 1
            first, last = billed_days(stay, today)
            days = max(0, (min(last, cutoff) - max(first, start)).days)
            bucket["billed_guest_days"] += days
            bucket["revenue"] += days * stay.daily_rate
    total = sum((row["revenue"] for row in buckets.values()), Decimal("0.00"))
    for row in buckets.values():
        row["clients_count"] = len(row.pop("clients"))
        row["revenue"] = str(row["revenue"])
    return {
        "year": today.year,
        "quarter": quarter,
        "start": start,
        "end": stop - timedelta(days=1),
        "as_of": today,
        "currency": "RUB",
        "billing": "Тариф за гостя/ночь; начисленный доход, без учёта платежей",
        "rooms": list(buckets.values()),
        "floors": list(
            Floor.objects.annotate(rooms_count=Count("rooms")).values("id", "number", "rooms_count")
        ),
        "total_revenue": str(total),
    }
