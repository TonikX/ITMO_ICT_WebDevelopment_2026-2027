import datetime
from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q


class RoomType(models.Model):
    name = models.CharField("Название", max_length=20, unique=True)
    places = models.PositiveSmallIntegerField(
        "Число мест", validators=[MinValueValidator(1), MaxValueValidator(3)]
    )
    price_per_day = models.DecimalField(
        "Стоимость в сутки", max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    class Meta:
        db_table = "room_type"
        verbose_name = "Тип номера"
        verbose_name_plural = "Типы номеров"

    def __str__(self):
        return self.name


class Floor(models.Model):
    number = models.SmallIntegerField("Номер этажа", unique=True)

    class Meta:
        db_table = "floor"
        ordering = ["number"]
        verbose_name = "Этаж"
        verbose_name_plural = "Этажи"

    def __str__(self):
        return f"Этаж {self.number}"


class Room(models.Model):
    room_type = models.ForeignKey(
        RoomType, on_delete=models.PROTECT, related_name="rooms", verbose_name="Тип"
    )
    floor = models.ForeignKey(
        Floor, on_delete=models.PROTECT, related_name="rooms", verbose_name="Этаж"
    )
    room_number = models.CharField("Номер комнаты", max_length=10, unique=True)
    phone = models.CharField("Телефон", max_length=20, unique=True)

    class Meta:
        db_table = "room"
        ordering = ["room_number"]
        verbose_name = "Номер"
        verbose_name_plural = "Номера"

    def __str__(self):
        return f"№{self.room_number}"


class Guest(models.Model):
    passport = models.CharField("Паспорт", max_length=20, unique=True)
    last_name = models.CharField("Фамилия", max_length=50)
    first_name = models.CharField("Имя", max_length=50)
    middle_name = models.CharField("Отчество", max_length=50, null=True, blank=True)
    city = models.CharField("Город", max_length=100)

    class Meta:
        db_table = "guest"
        ordering = ["last_name", "first_name"]
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Stay(models.Model):
    """Одно заселение: один номер, один период, один или несколько клиентов."""

    room = models.ForeignKey(
        Room, on_delete=models.PROTECT, related_name="stays", verbose_name="Номер"
    )
    guests = models.ManyToManyField(
        Guest, through="StayGuest", related_name="stays", verbose_name="Клиенты"
    )
    check_in = models.DateField("Дата поселения")
    check_out = models.DateField("Дата выселения", null=True, blank=True)

    class Meta:
        db_table = "stay"
        ordering = ["-check_in", "-id"]
        verbose_name = "Проживание"
        verbose_name_plural = "Проживания"
        constraints = [
            models.CheckConstraint(
                condition=Q(check_out__isnull=True) | Q(check_out__gte=F("check_in")),
                name="stay_check_out_after_check_in",
            )
        ]

    def __str__(self):
        return f"Проживание #{self.pk} в {self.room}"


class StayGuest(models.Model):
    stay = models.ForeignKey(
        Stay, on_delete=models.CASCADE, related_name="stay_guests"
    )
    guest = models.ForeignKey(
        Guest, on_delete=models.PROTECT, related_name="guest_stays"
    )

    class Meta:
        db_table = "stay_guest"
        constraints = [
            models.UniqueConstraint(fields=["stay", "guest"], name="uniq_stay_guest")
        ]


class Employee(models.Model):
    last_name = models.CharField("Фамилия", max_length=50)
    first_name = models.CharField("Имя", max_length=50)
    middle_name = models.CharField("Отчество", max_length=50, null=True, blank=True)
    hired_at = models.DateField("Принят на работу", default=datetime.date.today)
    fired_at = models.DateField("Уволен", null=True, blank=True)
    is_active = models.BooleanField("Работает", default=True)

    class Meta:
        db_table = "employee"
        ordering = ["last_name", "first_name"]
        verbose_name = "Служащий"
        verbose_name_plural = "Служащие"

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class CleaningSchedule(models.Model):
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="schedule",
        verbose_name="Служащий",
    )
    floor = models.ForeignKey(
        Floor, on_delete=models.PROTECT, related_name="cleaning_schedule",
        verbose_name="Этаж",
    )
    weekday = models.PositiveSmallIntegerField(
        "День недели (1 = понедельник)",
        validators=[MinValueValidator(1), MaxValueValidator(7)],
    )

    class Meta:
        db_table = "cleaning_schedule"
        ordering = ["employee_id", "weekday"]
        verbose_name = "Расписание уборки"
        verbose_name_plural = "Расписание уборки"
        constraints = [
            models.UniqueConstraint(
                fields=["employee", "weekday"], name="uniq_employee_weekday"
            ),
            models.CheckConstraint(
                condition=Q(weekday__gte=1) & Q(weekday__lte=7),
                name="weekday_between_1_and_7",
            ),
        ]
