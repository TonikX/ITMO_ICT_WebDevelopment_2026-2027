"""Public, advisory availability without any customer information."""

from datetime import date, datetime, time, timedelta
from math import ceil

from django.utils import timezone

from bookings.models import Booking
from club.models import OpeningHours, Table


def get_availability(*, table: Table, day: date) -> dict:
    """Return occupied intervals and free elementary slots in club local time."""
    zone = timezone.get_default_timezone()
    midnight = datetime.combine(day, time.min, tzinfo=zone)
    next_day = midnight + timedelta(days=1)
    busy = list(
        Booking.objects.filter(
            table=table,
            status=Booking.Status.CONFIRMED,
            starts_at__lt=next_day,
            ends_at__gt=midnight,
        )
        .order_by("starts_at")
        .values_list("starts_at", "ends_at")
    )
    hours = OpeningHours.objects.filter(weekday=day.isoweekday()).first()
    free = []
    now = timezone.now()
    if hours is not None and not hours.is_closed and table.is_active and table.tariff.is_active:
        opens = datetime.combine(day, hours.opens_at, tzinfo=zone)
        closes = datetime.combine(day, hours.closes_at, tzinfo=zone)
        seconds = (opens - midnight).total_seconds()
        cursor = midnight + timedelta(seconds=ceil(seconds / 1800) * 1800)
        while cursor + timedelta(minutes=30) <= closes:
            end = cursor + timedelta(minutes=30)
            if cursor > now and not any(start < end and finish > cursor for start, finish in busy):
                free.append({"starts_at": cursor.isoformat(), "ends_at": end.isoformat()})
            cursor = end
    return {
        "table": table.pk,
        "date": day.isoformat(),
        "timezone": str(zone),
        "slot_minutes": 30,
        "max_duration_minutes": 240,
        "busy": [
            {
                "starts_at": timezone.localtime(start, zone).isoformat(),
                "ends_at": timezone.localtime(end, zone).isoformat(),
            }
            for start, end in busy
        ],
        "free_slots": free,
    }
