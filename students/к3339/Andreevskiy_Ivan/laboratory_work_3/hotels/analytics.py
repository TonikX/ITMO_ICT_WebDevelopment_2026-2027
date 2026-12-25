from datetime import date
from decimal import Decimal

from django.db.models import Count, Q
from django.utils import timezone

from .models import Floor, Room, Stay, overlaps


def quarterly_report(quarter, as_of=None):
    today = timezone.localdate()
    as_of = as_of or today
    if as_of > today:
        raise ValueError("Дата отчёта не может быть позже сегодняшней.")
    year = today.year
    start = date(year, (quarter - 1) * 3 + 1, 1)
    end = date(year + 1, 1, 1) if quarter == 4 else date(year, quarter * 3 + 1, 1)
    cutoff = min(end, as_of)
    by_room = {
        room.pk: {
            "room_id": room.pk,
            "room_number": room.number,
            "floor": room.floor.number,
            "client_ids": set(),
            "revenue": Decimal("0.00"),
        }
        for room in Room.objects.select_related("floor").all()
    }
    stays = (
        overlaps(Stay.objects.prefetch_related("guests"), start, cutoff)
        if cutoff > start
        else Stay.objects.none()
    )
    for stay in stays:
        left = max(start, stay.check_in)
        right = min(cutoff, stay.check_out or cutoff)
        nights = max((right - left).days, 0)
        if nights:
            by_room[stay.room_id]["client_ids"].update(guest.pk for guest in stay.guests.all())
            by_room[stay.room_id]["revenue"] += stay.daily_rate * nights
    rows = []
    total = Decimal("0.00")
    for row in by_room.values():
        total += row["revenue"]
        rows.append(
            {
                **{k: v for k, v in row.items() if k != "client_ids"},
                "client_count": len(row["client_ids"]),
                "revenue": str(row["revenue"]),
            }
        )
    return {
        "year": year,
        "quarter": quarter,
        "start": start,
        "end_exclusive": end,
        "as_of": as_of,
        "rooms": rows,
        "floors": list(
            Floor.objects.annotate(room_count=Count("rooms"))
            .order_by("number")
            .values("number", "room_count")
        ),
        "total_revenue": str(total),
    }


def vacant_rooms(day):
    occupied = Stay.objects.filter(check_in__lte=day).filter(Q(check_out__isnull=True) | Q(check_out__gt=day))
    return (
        Room.objects.exclude(stays__in=occupied)
        .select_related("floor", "room_type")
        .prefetch_related("stays")
    )
