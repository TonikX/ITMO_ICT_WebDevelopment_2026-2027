from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import serializers

from rooms.models import Booking


class PeriodSerializer(serializers.Serializer):
    start = serializers.DateField(required=False)
    end = serializers.DateField(required=False)

    def validate(self, attrs):
        start = attrs.get("start", timezone.localdate())
        end = attrs.get("end")
        if end is None:
            end = start + timedelta(days=min(29, (start.max - start).days))
        if start > end or (end - start).days > 365:
            raise serializers.ValidationError("Укажите период до 366 дней и дату конца не раньше начала.")
        return {"start": start, "end": end}


def by_status(queryset):
    return queryset.aggregate(**{
        status.value: Count("id", filter=Q(status=status))
        for status in Booking.Status
    })


def grouped_counts(queryset, fields):
    return list(queryset.values(*fields).annotate(
        applications=Count("id"),
        approved=Count("id", filter=Q(status=Booking.Status.APPROVED)),
    ).order_by(*fields))


def by_room(queryset):
    return grouped_counts(queryset, ["room__building__name", "room__code", "room_id"])


def by_day(queryset):
    return grouped_counts(queryset, ["day"])


def by_building(queryset):
    return grouped_counts(queryset, ["room__building__name", "room__building_id"])


QUERIES = {
    "by-status": by_status,
    "by-room": by_room,
    "by-day": by_day,
    "by-building": by_building,
}
