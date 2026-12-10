"""Домен гостиницы. Все изменения сериализуются одной блокировкой PostgreSQL."""

from contextlib import contextmanager
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import connection, models, transaction
from django.db.models import Q, F
from django.utils import timezone


@contextmanager
def hotel_transaction():
    # Для небольшой учебной гостиницы одна блокировка проще и надёжнее набора
    # разрозненных блокировок комнат, клиентов и расписаний. Освобождается при commit.
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(3441003)")
        yield


class ValidatedModel(models.Model):
    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        with hotel_transaction():
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        with hotel_transaction():
            return super().delete(*args, **kwargs)


class Floor(ValidatedModel):
    number = models.PositiveSmallIntegerField(unique=True, validators=[MinValueValidator(1)])
    description = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return "Этаж {}".format(self.number)


class RoomType(ValidatedModel):
    title = models.CharField(max_length=100, unique=True)
    capacity = models.PositiveSmallIntegerField(
        unique=True, validators=[MinValueValidator(1), MaxValueValidator(3)]
    )
    daily_rate = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )

    class Meta:
        ordering = ["capacity"]
        constraints = [
            models.CheckConstraint(
                check=Q(capacity__gte=1, capacity__lte=3), name="hotel_capacity_1_3"
            ),
            models.CheckConstraint(check=Q(daily_rate__gt=0), name="hotel_rate_positive"),
        ]

    def clean(self):
        if self.pk and RoomType.objects.filter(pk=self.pk).exclude(capacity=self.capacity).exists():
            if Stay.objects.filter(room__room_type=self).exists():
                raise ValidationError(
                    {"capacity": "Вместимость типа с историей проживания менять нельзя."}
                )

    def __str__(self):
        return self.title


class Room(ValidatedModel):
    number = models.CharField(max_length=20, unique=True)
    phone = models.CharField(max_length=40)
    floor = models.ForeignKey(Floor, on_delete=models.PROTECT, related_name="rooms")
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name="rooms")
    clients = models.ManyToManyField("Client", through="Stay", related_name="rooms")

    class Meta:
        ordering = ["number"]

    def clean(self):
        if self.pk and self.stays.exists():
            old = Room.objects.get(pk=self.pk)
            if old.floor_id != self.floor_id or old.room_type_id != self.room_type_id:
                raise ValidationError("Нельзя менять этаж или тип номера с историей проживания.")

    def __str__(self):
        return self.number


class Client(ValidatedModel):
    passport_number = models.CharField(max_length=30, unique=True)
    last_name = models.CharField(max_length=80)
    first_name = models.CharField(max_length=80)
    patronymic = models.CharField(max_length=80, blank=True)
    city = models.CharField(max_length=100)
    home_address = models.CharField(max_length=250)

    class Meta:
        ordering = ["last_name", "first_name", "id"]

    def __str__(self):
        return "{} {} {}".format(self.last_name, self.first_name, self.patronymic).strip()


class Stay(ValidatedModel):
    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name="stays")
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="stays")
    check_in = models.DateTimeField(default=timezone.now)
    check_out = models.DateTimeField(null=True, blank=True)
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2, editable=False)

    class Meta:
        ordering = ["-check_in", "-id"]
        constraints = [
            models.CheckConstraint(
                check=Q(check_out__isnull=True) | Q(check_out__gt=F("check_in")),
                name="hotel_stay_dates",
            ),
            models.CheckConstraint(check=Q(daily_rate__gt=0), name="hotel_stay_positive_rate"),
        ]

    def clean(self):
        if not self.check_in or not self.room_id or not self.client_id:
            return
        if self.check_in > timezone.now():
            raise ValidationError({"check_in": "Это учёт заселений, дата не может быть в будущем."})
        if self.check_out and (self.check_out <= self.check_in or self.check_out > timezone.now()):
            raise ValidationError(
                {"check_out": "Выезд должен быть после заезда и не позднее текущего времени."}
            )
        others = Stay.objects.exclude(pk=self.pk).filter(
            Q(check_out__isnull=True) | Q(check_out__gt=self.check_in)
        )
        if self.check_out:
            others = others.filter(check_in__lt=self.check_out)
        if others.filter(client_id=self.client_id).exists():
            raise ValidationError({"client": "У клиента уже есть пересекающееся проживание."})
        events = [(self.check_in, 1)]
        if self.check_out:
            events.append((self.check_out, -1))
        for stay in others.filter(room_id=self.room_id):
            events.append((max(stay.check_in, self.check_in), 1))
            if stay.check_out:
                events.append((stay.check_out, -1))
        count = 0
        capacity = Room.objects.select_related("room_type").get(pk=self.room_id).room_type.capacity
        for _, delta in sorted(events):  # Выезд (-1) перед заездом (+1) в тот же момент.
            count += delta
            if count > capacity:
                raise ValidationError({"room": "Недостаточно мест на выбранный период."})

    def save(self, *args, **kwargs):
        with hotel_transaction():
            if not self.pk:
                self.daily_rate = (
                    Room.objects.select_related("room_type")
                    .get(pk=self.room_id)
                    .room_type.daily_rate
                )
            else:
                original = Stay.objects.get(pk=self.pk)
                self.daily_rate = original.daily_rate
                if original.room_id != self.room_id:
                    raise ValidationError(
                        {"room": "Для переселения завершите старое и создайте новое проживание."}
                    )
            return super().save(*args, **kwargs)


class Employee(ValidatedModel):
    last_name = models.CharField(max_length=80)
    first_name = models.CharField(max_length=80)
    patronymic = models.CharField(max_length=80, blank=True)
    hired_on = models.DateField(default=timezone.localdate)
    dismissed_on = models.DateField(null=True, blank=True)
    floors = models.ManyToManyField(Floor, through="CleaningSchedule", related_name="employees")

    class Meta:
        ordering = ["last_name", "first_name", "id"]
        constraints = [
            models.CheckConstraint(
                check=Q(dismissed_on__isnull=True) | Q(dismissed_on__gt=F("hired_on")),
                name="hotel_employment_dates",
            )
        ]

    def clean(self):
        if self.dismissed_on and self.hired_on and self.dismissed_on <= self.hired_on:
            raise ValidationError({"dismissed_on": "Увольнение должно быть позже приёма."})
        if self.pk:
            if self.schedules.filter(effective_from__lt=self.hired_on).exists():
                raise ValidationError({"hired_on": "До этой даты уже есть расписание."})
            schedules = self.schedules
            if (
                self.dismissed_on
                and schedules.filter(
                    Q(effective_to__isnull=True) | Q(effective_to__gt=self.dismissed_on)
                ).exists()
            ):
                raise ValidationError(
                    {"dismissed_on": "Завершите расписания через действие dismiss."}
                )

    def __str__(self):
        return "{} {} {}".format(self.last_name, self.first_name, self.patronymic).strip()


class CleaningSchedule(ValidatedModel):
    WEEKDAYS = [
        (i, name)
        for i, name in enumerate(
            ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
        )
    ]
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="schedules")
    floor = models.ForeignKey(Floor, on_delete=models.PROTECT, related_name="schedules")
    weekday = models.PositiveSmallIntegerField(choices=WEEKDAYS)
    effective_from = models.DateField(default=timezone.localdate)
    effective_to = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["employee_id", "weekday", "effective_from", "id"]
        constraints = [
            models.CheckConstraint(check=Q(weekday__lte=6), name="hotel_weekday_range"),
            models.CheckConstraint(
                check=Q(effective_to__isnull=True) | Q(effective_to__gt=F("effective_from")),
                name="hotel_schedule_dates",
            ),
        ]

    def clean(self):
        if not self.effective_from or not self.employee_id:
            return
        if self.effective_to and self.effective_to <= self.effective_from:
            raise ValidationError({"effective_to": "Окончание должно быть позже начала."})
        employee = Employee.objects.get(pk=self.employee_id)
        if self.effective_from < employee.hired_on or (
            employee.dismissed_on
            and (not self.effective_to or self.effective_to > employee.dismissed_on)
        ):
            raise ValidationError("Расписание выходит за период работы сотрудника.")
        others = CleaningSchedule.objects.filter(
            employee_id=self.employee_id, weekday=self.weekday
        ).exclude(pk=self.pk)
        others = others.filter(
            Q(effective_to__isnull=True) | Q(effective_to__gt=self.effective_from)
        )
        if self.effective_to:
            others = others.filter(effective_from__lt=self.effective_to)
        if others.exists():
            raise ValidationError(
                "В этот день недели у сотрудника уже назначен этаж на пересекающийся период."
            )
