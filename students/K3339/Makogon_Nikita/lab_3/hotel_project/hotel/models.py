from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q


class RoomType(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Название типа")
    capacity = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3)],
        verbose_name="Вместимость",
    )
    price_per_day = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Стоимость в сутки",
    )

    class Meta:
        db_table = "room_type"
        verbose_name = "Тип номера"
        verbose_name_plural = "Типы номеров"

    def __str__(self):
        return f"{self.name} ({self.capacity} мест, {self.price_per_day} руб./сут.)"


class Floor(models.Model):
    number = models.PositiveSmallIntegerField(unique=True, verbose_name="Номер этажа")

    class Meta:
        db_table = "floor"
        ordering = ["number"]
        verbose_name = "Этаж"
        verbose_name_plural = "Этажи"

    def __str__(self):
        return f"Этаж {self.number}"


class Room(models.Model):
    room_number = models.CharField(max_length=10, unique=True, verbose_name="Номер комнаты")
    phone = models.CharField(max_length=20, unique=True, verbose_name="Телефон")
    floor = models.ForeignKey(
        Floor,
        on_delete=models.PROTECT,
        related_name="rooms",
        verbose_name="Этаж",
    )
    room_type = models.ForeignKey(
        RoomType,
        on_delete=models.PROTECT,
        related_name="rooms",
        verbose_name="Тип номера",
    )

    class Meta:
        db_table = "room"
        ordering = ["room_number"]
        verbose_name = "Номер"
        verbose_name_plural = "Номера"

    def __str__(self):
        return f"№{self.room_number} ({self.room_type.name}, этаж {self.floor.number})"


class Client(models.Model):
    passport_number = models.CharField(max_length=20, unique=True, verbose_name="Номер паспорта")
    last_name = models.CharField(max_length=100, verbose_name="Фамилия")
    first_name = models.CharField(max_length=100, verbose_name="Имя")
    patronymic = models.CharField(max_length=100, blank=True, default="", verbose_name="Отчество")
    residence = models.CharField("Место жительства", max_length=150)
    rooms = models.ManyToManyField(
        Room,
        through="Stay",
        related_name="clients",
        verbose_name="Номера проживания",
    )

    class Meta:
        db_table = "client"
        ordering = ["last_name", "first_name"]
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"

    def __str__(self):
        full_name = f"{self.last_name} {self.first_name} {self.patronymic}".strip()
        return f"{full_name} ({self.passport_number})"


class Stay(models.Model):
    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="stays",
        verbose_name="Клиент",
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name="stays",
        verbose_name="Номер",
    )
    check_in_date = models.DateField(verbose_name="Дата поселения")
    check_out_date = models.DateField(null=True, blank=True, verbose_name="Дата выселения")
    price_per_day = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Стоимость суток на момент заселения",
    )
    arrival_city = models.CharField("Город прибытия", max_length=100)

    class Meta:
        db_table = "stay"
        ordering = ["-check_in_date", "-id"]
        verbose_name = "Проживание"
        verbose_name_plural = "Проживания"
        constraints = [
            models.CheckConstraint(
                condition=Q(check_out_date__isnull=True) | Q(check_out_date__gte=F("check_in_date")),
                name="stay_checkout_gte_checkin",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.price_per_day is None and self.room_id:
            self.price_per_day = self.room.room_type.price_per_day
        super().save(*args, **kwargs)

    def __str__(self):
        out = self.check_out_date or "по наст. время"
        return f"{self.client} — комн. {self.room.room_number} ({self.check_in_date} – {out})"


class Staff(models.Model):
    last_name = models.CharField(max_length=100, verbose_name="Фамилия")
    first_name = models.CharField(max_length=100, verbose_name="Имя")
    patronymic = models.CharField(max_length=100, blank=True, default="", verbose_name="Отчество")
    hire_date = models.DateField(verbose_name="Дата приёма")
    dismissal_date = models.DateField(null=True, blank=True, verbose_name="Дата увольнения")
    is_active = models.BooleanField(default=True, verbose_name="Работает в штате")
    floors = models.ManyToManyField(
        Floor,
        through="CleaningSchedule",
        related_name="staff_members",
        verbose_name="Убираемые этажи",
    )

    class Meta:
        db_table = "staff"
        ordering = ["last_name", "first_name"]
        verbose_name = "Служащий"
        verbose_name_plural = "Служащие"
        constraints = [
            models.CheckConstraint(
                condition=Q(dismissal_date__isnull=True) | Q(dismissal_date__gte=F("hire_date")),
                name="staff_dismissal_gte_hire",
            ),
        ]

    def __str__(self):
        full_name = f"{self.last_name} {self.first_name} {self.patronymic}".strip()
        status = "активен" if self.is_active else "уволен"
        return f"{full_name} ({status})"


class CleaningSchedule(models.Model):
    class DayOfWeek(models.IntegerChoices):
        MONDAY = 1, "Понедельник"
        TUESDAY = 2, "Вторник"
        WEDNESDAY = 3, "Среда"
        THURSDAY = 4, "Четверг"
        FRIDAY = 5, "Пятница"
        SATURDAY = 6, "Суббота"
        SUNDAY = 7, "Воскресенье"

    staff = models.ForeignKey(
        Staff,
        on_delete=models.CASCADE,
        related_name="cleaning_schedules",
        verbose_name="Служащий",
    )
    floor = models.ForeignKey(
        Floor,
        on_delete=models.CASCADE,
        related_name="cleaning_schedules",
        verbose_name="Этаж",
    )
    day_of_week = models.PositiveSmallIntegerField(
        choices=DayOfWeek.choices,
        verbose_name="День недели",
    )

    class Meta:
        db_table = "cleaning_schedule"
        ordering = ["day_of_week", "floor__number"]
        verbose_name = "Расписание уборки"
        verbose_name_plural = "Расписание уборки"
        constraints = [
            models.UniqueConstraint(
                fields=["staff", "day_of_week"],
                name="unique_staff_per_day",
            ),
            models.UniqueConstraint(
                fields=["floor", "day_of_week"],
                name="unique_floor_per_day",
            ),
        ]

    def __str__(self):
        return f"{self.get_day_of_week_display()}: {self.floor} — {self.staff}"