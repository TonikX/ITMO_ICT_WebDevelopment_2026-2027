"""Booking inputs never accept ownership, tariff, status or price."""

from datetime import datetime

from django.utils import timezone
from rest_framework import serializers

from api.common import StrictInputMixin
from bookings.models import Booking
from bookings.services import create_booking
from club.models import Table


class AwareDateTimeField(serializers.DateTimeField):
    """Require an explicit timezone instead of assuming local time."""

    def enforce_timezone(self, value: datetime) -> datetime:
        if timezone.is_naive(value):
            self.fail("invalid", format="ISO 8601 с часовым поясом")
        return super().enforce_timezone(value)


class BookingSerializer(StrictInputMixin, serializers.ModelSerializer):
    """Create through the service and return preserved booking details."""

    table = serializers.PrimaryKeyRelatedField(queryset=Table.objects.all())
    starts_at = AwareDateTimeField()
    ends_at = AwareDateTimeField()

    class Meta:
        model = Booking
        fields = [
            "id",
            "user",
            "table",
            "tariff",
            "starts_at",
            "ends_at",
            "status",
            "total_price",
            "created_at",
            "cancelled_at",
        ]
        read_only_fields = [
            name for name in fields if name not in ["table", "starts_at", "ends_at"]
        ]
        # Cross-field business checks belong to the locked service, not stale serializer queries.
        validators = []

    def create(self, validated_data: dict) -> Booking:
        return create_booking(
            actor=self.context["request"].user,
            table_id=validated_data.pop("table").pk,
            **validated_data,
        )
