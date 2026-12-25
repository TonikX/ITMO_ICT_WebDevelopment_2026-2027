from decimal import Decimal

from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateRangeField, RangeOperators
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Count, F, Q, Value

from .transactions import hotel_transaction


class DateRange(models.Func):
    function = "DATERANGE"
    output_field = DateRangeField()


def overlaps(queryset, start, end, lower="check_in", upper="check_out"):
    queryset = queryset.filter(Q(**{upper + "__isnull": True}) | Q(**{upper + "__gt": start}))
    if end is not None:
        queryset = queryset.filter(**{lower + "__lt": end})
    return queryset


class ValidatedModel(models.Model):
    class Meta:
        abstract = True

    @hotel_transaction
    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class Floor(ValidatedModel):
    number = models.IntegerField(unique=True)

    class Meta:
        db_table = "floor"
        ordering = ["number"]

    def __str__(self):
        return f"Этаж {self.number}"


class RoomType(ValidatedModel):
    TYPES = [("single", "Одноместный"), ("double", "Двухместный"), ("triple", "Трёхместный")]
    name = models.CharField(max_length=20, choices=TYPES, unique=True)
    capacity = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(3)])
    daily_price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )

    class Meta:
        db_table = "room_type"
        ordering = ["capacity"]
        constraints = [
            models.CheckConstraint(condition=Q(daily_price__gt=0), name="roomtype_positive_price"),
            models.CheckConstraint(
                condition=Q(name="single", capacity=1)
                | Q(name="double", capacity=2)
                | Q(name="triple", capacity=3),
                name="roomtype_capacity_matches",
            ),
        ]

    def clean(self):
        expected = {"single": 1, "double": 2, "triple": 3}.get(self.name)
        if expected != self.capacity:
            raise ValidationError({"capacity": "Вместимость должна соответствовать типу номера."})
        if (
            self.pk
            and Stay.objects.filter(room__room_type_id=self.pk)
            .annotate(n=Count("memberships"))
            .filter(n__gt=self.capacity)
            .exists()
        ):
            raise ValidationError("Изменение вместимости противоречит сохранённым заселениям.")

    def __str__(self):
        return self.get_name_display()


class Room(ValidatedModel):
    number = models.CharField(max_length=10, unique=True)
    floor = models.ForeignKey(Floor, on_delete=models.PROTECT, related_name="rooms")
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name="rooms")
    phone = models.CharField(max_length=20)

    class Meta:
        db_table = "room"
        ordering = ["number"]

    def clean(self):
        if self.pk:
            previous = Room.objects.get(pk=self.pk)
            if previous.floor_id != self.floor_id and self.stays.exists():
                raise ValidationError({"floor": "Нельзя менять этаж номера с историей проживания."})
            if (
                self.room_type_id
                and self.stays.annotate(n=Count("memberships")).filter(n__gt=self.room_type.capacity).exists()
            ):
                raise ValidationError(
                    {"room_type": "Новая вместимость меньше числа гостей в сохранённом заселении."}
                )

    def __str__(self):
        return self.number


class Guest(ValidatedModel):
    passport_number = models.CharField(max_length=20, unique=True)
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    patronymic = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        db_table = "guest"
        ordering = ["last_name", "first_name", "id"]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Stay(ValidatedModel):
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="stays")
    check_in = models.DateField()
    check_out = models.DateField(null=True, blank=True)
    daily_rate = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    guests = models.ManyToManyField(Guest, through="StayGuest", related_name="stays")

    class Meta:
        db_table = "stay"
        ordering = ["-check_in", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(check_out__isnull=True) | Q(check_out__gt=F("check_in")), name="stay_dates_valid"
            ),
            models.CheckConstraint(condition=Q(daily_rate__gt=0), name="stay_rate_positive"),
            ExclusionConstraint(
                name="stay_room_no_overlap",
                expressions=[
                    ("room", RangeOperators.EQUAL),
                    (DateRange("check_in", "check_out", Value("[)")), RangeOperators.OVERLAPS),
                ],
            ),
        ]

    def clean(self):
        if not self.check_in or not self.room_id:
            return
        if self.check_out and self.check_out <= self.check_in:
            raise ValidationError({"check_out": "Дата выезда должна быть позже даты заезда."})
        if overlaps(
            Stay.objects.filter(room_id=self.room_id).exclude(pk=self.pk), self.check_in, self.check_out
        ).exists():
            raise ValidationError({"room": "Номер занят в указанный период."})
        if self.pk:
            if self.memberships.count() > self.room.room_type.capacity:
                raise ValidationError({"room": "В новом номере недостаточно мест."})
            other = Stay.objects.filter(guests__in=self.guests.all()).exclude(pk=self.pk)
            if overlaps(other, self.check_in, self.check_out).exists():
                raise ValidationError("Клиент уже проживает в гостинице в этот период.")

    def __str__(self):
        return f"{self.room} с {self.check_in}"


class StayGuest(ValidatedModel):
    stay = models.ForeignKey(Stay, on_delete=models.CASCADE, related_name="memberships")
    guest = models.ForeignKey(Guest, on_delete=models.PROTECT, related_name="memberships")
    origin_city = models.CharField(max_length=100)

    class Meta:
        db_table = "stay_guest"
        ordering = ["id"]
        constraints = [models.UniqueConstraint(fields=["stay", "guest"], name="stayguest_pair_unique")]

    def clean(self):
        if not self.stay_id or not self.guest_id:
            return
        stay = self.stay
        if (
            StayGuest.objects.filter(stay_id=self.stay_id).exclude(pk=self.pk).count()
            >= stay.room.room_type.capacity
        ):
            raise ValidationError("Превышена вместимость номера.")
        other = Stay.objects.filter(guests__id=self.guest_id).exclude(pk=self.stay_id)
        if overlaps(other, stay.check_in, stay.check_out).exists():
            raise ValidationError({"guest": "Клиент уже заселён на пересекающиеся даты."})


class Employee(ValidatedModel):
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    patronymic = models.CharField(max_length=100, null=True, blank=True)
    hired_on = models.DateField()
    dismissed_on = models.DateField(null=True, blank=True)
    floors = models.ManyToManyField(Floor, through="CleaningSchedule", related_name="employees")

    class Meta:
        db_table = "employee"
        ordering = ["last_name", "id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(dismissed_on__isnull=True) | Q(dismissed_on__gt=F("hired_on")),
                name="employee_dates_valid",
            )
        ]

    def clean(self):
        if self.dismissed_on and self.hired_on and self.dismissed_on <= self.hired_on:
            raise ValidationError({"dismissed_on": "Дата увольнения должна быть позже даты приёма."})
        if self.pk:
            schedules = self.cleaning_schedules.all()
            if schedules.filter(valid_from__lt=self.hired_on).exists():
                raise ValidationError("Назначения не могут начинаться до приёма на работу.")
            if (
                self.dismissed_on
                and schedules.filter(Q(valid_to__isnull=True) | Q(valid_to__gt=self.dismissed_on)).exists()
            ):
                raise ValidationError("Сначала закройте расписание или используйте операцию увольнения.")

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class CleaningSchedule(ValidatedModel):
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="cleaning_schedules")
    floor = models.ForeignKey(Floor, on_delete=models.PROTECT, related_name="cleaning_schedules")
    weekday = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(7)])
    valid_from = models.DateField()
    valid_to = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "cleaning_schedule"
        ordering = ["weekday", "valid_from", "id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(weekday__gte=1, weekday__lte=7), name="schedule_weekday_valid"
            ),
            models.CheckConstraint(
                condition=Q(valid_to__isnull=True) | Q(valid_to__gt=F("valid_from")),
                name="schedule_dates_valid",
            ),
            ExclusionConstraint(
                name="employee_weekday_no_overlap",
                expressions=[
                    ("employee", RangeOperators.EQUAL),
                    ("weekday", RangeOperators.EQUAL),
                    (DateRange("valid_from", "valid_to", Value("[)")), RangeOperators.OVERLAPS),
                ],
            ),
        ]

    def clean(self):
        if not self.employee_id or not self.valid_from:
            return
        if self.valid_to and self.valid_to <= self.valid_from:
            raise ValidationError({"valid_to": "Конец периода должен быть позже начала."})
        employee = self.employee
        if self.valid_from < employee.hired_on or (
            employee.dismissed_on and (not self.valid_to or self.valid_to > employee.dismissed_on)
        ):
            raise ValidationError("Назначение выходит за период работы сотрудника.")
        other = CleaningSchedule.objects.filter(employee_id=self.employee_id, weekday=self.weekday).exclude(
            pk=self.pk
        )
        if overlaps(other, self.valid_from, self.valid_to, "valid_from", "valid_to").exists():
            raise ValidationError("Сотруднику уже назначен этаж на этот день недели и период.")
