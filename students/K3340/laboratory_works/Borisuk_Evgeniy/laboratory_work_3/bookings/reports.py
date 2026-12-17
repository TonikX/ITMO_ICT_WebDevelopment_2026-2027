"""Administrator aggregates over bookings starting within a local date interval."""

from django.db.models import Count, DurationField, F, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from bookings.models import Booking


class ReportPeriodSerializer(serializers.Serializer):
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    def validate(self, attrs):
        if attrs["date_from"] > attrs["date_to"]:
            raise serializers.ValidationError("Начало периода должно быть не позже окончания.")
        return attrs


def booking_totals() -> dict:
    return {
        "booking_count": Count("pk"),
        "booking_value": Sum("total_price"),
        "duration": Sum(F("ends_at") - F("starts_at"), output_field=DurationField()),
    }


def format_totals(row: dict) -> dict:
    row["booking_value"] = format(row["booking_value"] or 0, ".2f")
    duration = row.pop("duration")
    row["booked_minutes"] = int(duration.total_seconds() // 60) if duration else 0
    return row


class BookingReportViewSet(viewsets.ViewSet):
    """Four read-only reports; monetary totals describe reservations, not payments."""

    permission_classes = [IsAdminUser]
    http_method_names = ["get", "head", "options"]

    def get_bookings(self):
        period = ReportPeriodSerializer(data=self.request.query_params)
        period.is_valid(raise_exception=True)
        dates = period.validated_data
        return (
            Booking.objects.annotate(
                day=TruncDate("starts_at", tzinfo=timezone.get_default_timezone())
            )
            .filter(day__range=(dates["date_from"], dates["date_to"]))
            .order_by()
        )

    @action(detail=False, methods=["get"])
    def summary(self, request):
        bookings = self.get_bookings()
        confirmed = bookings.filter(status=Booking.Status.CONFIRMED)
        result = confirmed.aggregate(**booking_totals(), client_count=Count("user", distinct=True))
        result["cancelled_count"] = bookings.filter(status=Booking.Status.CANCELLED).count()
        return Response(format_totals(result))

    def grouped(self, *fields):
        rows = (
            self.get_bookings()
            .filter(status=Booking.Status.CONFIRMED)
            .values(*fields)
            .annotate(**booking_totals())
            .order_by(fields[-1])
        )
        return Response([format_totals(row) for row in rows])

    @action(detail=False, methods=["get"])
    def tables(self, request):
        return self.grouped("table_id", "table__number")

    @action(detail=False, methods=["get"])
    def days(self, request):
        return self.grouped("day")

    @action(detail=False, methods=["get"])
    def clients(self, request):
        return self.grouped("user__username", "user_id")
