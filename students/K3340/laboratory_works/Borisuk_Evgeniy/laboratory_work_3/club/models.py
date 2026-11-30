"""Catalog records and weekly opening hours of one club."""

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q


class BilliardType(models.Model):
    """Billiard discipline available at the club."""

    name = models.CharField("название", max_length=80, unique=True)
    description = models.TextField("описание", blank=True, default="")

    class Meta:
        db_table = "billiard_types"
        ordering = ["name"]
        verbose_name = "тип бильярда"
        verbose_name_plural = "типы бильярда"


class Tariff(models.Model):
    """A price version; changing versions belongs to the service layer."""

    code = models.CharField("код версии", max_length=40, unique=True)
    name = models.CharField("название", max_length=100)
    hourly_price = models.DecimalField("цена часа, RUB", max_digits=10, decimal_places=2)
    is_active = models.BooleanField("активен", default=True)
    created_at = models.DateTimeField("создан", auto_now_add=True)

    class Meta:
        db_table = "tariffs"
        ordering = ["code"]
        verbose_name = "тариф"
        verbose_name_plural = "тарифы"
        constraints = [
            models.CheckConstraint(condition=Q(hourly_price__gt=0), name="tariff_price_positive"),
        ]


class Table(models.Model):
    """A physical table with its current discipline and tariff."""

    number = models.PositiveSmallIntegerField("номер", unique=True)
    billiard_type = models.ForeignKey(
        BilliardType, on_delete=models.PROTECT, related_name="tables", verbose_name="тип бильярда"
    )
    tariff = models.ForeignKey(
        Tariff, on_delete=models.PROTECT, related_name="tables", verbose_name="текущий тариф"
    )
    description = models.TextField("описание", blank=True, default="")
    is_active = models.BooleanField("доступен", default=True)

    class Meta:
        db_table = "billiard_tables"
        ordering = ["number"]
        verbose_name = "стол"
        verbose_name_plural = "столы"
        constraints = [
            models.CheckConstraint(condition=Q(number__gt=0), name="table_number_positive"),
        ]


class OpeningHours(models.Model):
    """One local-time interval per weekday; overnight shifts are excluded."""

    class Weekday(models.IntegerChoices):
        MONDAY = 1, "Понедельник"
        TUESDAY = 2, "Вторник"
        WEDNESDAY = 3, "Среда"
        THURSDAY = 4, "Четверг"
        FRIDAY = 5, "Пятница"
        SATURDAY = 6, "Суббота"
        SUNDAY = 7, "Воскресенье"

    weekday = models.PositiveSmallIntegerField(
        "день недели",
        primary_key=True,
        choices=Weekday.choices,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
    )
    is_closed = models.BooleanField("закрыто", default=True)
    opens_at = models.TimeField("открытие", null=True, blank=True)
    closes_at = models.TimeField("закрытие", null=True, blank=True)

    class Meta:
        db_table = "opening_hours"
        ordering = ["weekday"]
        verbose_name = "часы работы"
        verbose_name_plural = "часы работы"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(is_closed=True, opens_at__isnull=True, closes_at__isnull=True)
                    | Q(
                        is_closed=False,
                        opens_at__isnull=False,
                        closes_at__isnull=False,
                        opens_at__lt=F("closes_at"),
                    )
                ),
                name="opening_hours_interval_valid",
            ),
        ]
