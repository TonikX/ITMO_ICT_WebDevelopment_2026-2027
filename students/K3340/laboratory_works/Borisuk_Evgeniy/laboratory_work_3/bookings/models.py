"""Booking storage with PostgreSQL protection against overlapping intervals."""

from django.conf import settings
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateTimeRangeField, RangeBoundary, RangeOperators
from django.db import models
from django.db.models import F, Q


class TimestampRange(models.Func):
    """Build a PostgreSQL timestamp range from the two booking boundaries."""

    function = "TSTZRANGE"
    output_field = DateTimeRangeField()


class Booking(models.Model):
    """A reservation whose original tariff and total are preserved."""

    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Подтверждено"
        CANCELLED = "cancelled", "Отменено"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="bookings",
        verbose_name="клиент",
    )
    table = models.ForeignKey(
        "club.Table", on_delete=models.PROTECT, related_name="bookings", verbose_name="стол"
    )
    tariff = models.ForeignKey(
        "club.Tariff", on_delete=models.PROTECT, related_name="bookings", verbose_name="тариф"
    )
    starts_at = models.DateTimeField("начало")
    ends_at = models.DateTimeField("окончание")
    status = models.CharField(
        "статус", max_length=16, choices=Status.choices, default=Status.CONFIRMED
    )
    total_price = models.DecimalField("сумма, RUB", max_digits=12, decimal_places=2)
    created_at = models.DateTimeField("создано", auto_now_add=True)
    cancelled_at = models.DateTimeField("отменено", null=True, blank=True)

    class Meta:
        db_table = "bookings"
        ordering = ["-starts_at", "-pk"]
        verbose_name = "бронирование"
        verbose_name_plural = "бронирования"
        indexes = [models.Index(fields=["user", "starts_at"], name="booking_user_start_idx")]
        constraints = [
            models.CheckConstraint(
                condition=Q(starts_at__lt=F("ends_at")), name="booking_start_before_end"
            ),
            models.CheckConstraint(condition=Q(total_price__gt=0), name="booking_price_positive"),
            models.CheckConstraint(
                condition=(
                    Q(status="confirmed", cancelled_at__isnull=True)
                    | Q(status="cancelled", cancelled_at__isnull=False)
                ),
                name="booking_status_cancellation_valid",
            ),
            ExclusionConstraint(
                name="booking_no_confirmed_overlap",
                expressions=[
                    ("table", RangeOperators.EQUAL),
                    (
                        TimestampRange("starts_at", "ends_at", RangeBoundary()),
                        RangeOperators.OVERLAPS,
                    ),
                ],
                condition=Q(status="confirmed"),
            ),
        ]
