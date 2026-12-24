from django.core.validators import MinValueValidator
from django.db import models


class Floor(models.Model):
    number = models.PositiveSmallIntegerField(unique=True, validators=[MinValueValidator(1)])

    class Meta:
        ordering = ("number",)

    def __str__(self):
        return str(self.number)


class Room(models.Model):
    class Kind(models.IntegerChoices):
        SINGLE = 1, "Одноместный"
        DOUBLE = 2, "Двухместный"
        TRIPLE = 3, "Трёхместный"

    number = models.CharField(max_length=12, unique=True)
    floor = models.ForeignKey(Floor, on_delete=models.PROTECT, related_name="rooms")
    kind = models.PositiveSmallIntegerField(choices=Kind.choices)
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    phone = models.CharField(max_length=30)

    class Meta:
        ordering = ("floor__number", "number")

    def __str__(self):
        return self.number


class Guest(models.Model):
    rooms = models.ManyToManyField(Room, through="Stay", related_name="guests")
    passport_number = models.CharField(max_length=32, unique=True)
    last_name = models.CharField(max_length=80)
    first_name = models.CharField(max_length=80)
    patronymic = models.CharField(max_length=80, blank=True)
    city = models.CharField(max_length=120)

    class Meta:
        ordering = ("last_name", "first_name", "id")

    def __str__(self):
        return " ".join(part for part in (self.last_name, self.first_name, self.patronymic) if part)


class Employee(models.Model):
    last_name = models.CharField(max_length=80)
    first_name = models.CharField(max_length=80)
    patronymic = models.CharField(max_length=80, blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ("last_name", "first_name", "id")

    def __str__(self):
        return " ".join(part for part in (self.last_name, self.first_name, self.patronymic) if part)


class CleaningShift(models.Model):
    class Day(models.IntegerChoices):
        MON = 1, "Понедельник"
        TUE = 2, "Вторник"
        WED = 3, "Среда"
        THU = 4, "Четверг"
        FRI = 5, "Пятница"
        SAT = 6, "Суббота"
        SUN = 7, "Воскресенье"

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="cleaning_shifts")
    weekday = models.PositiveSmallIntegerField(choices=Day.choices)
    floor = models.ForeignKey(Floor, on_delete=models.PROTECT, related_name="cleaning_shifts")

    class Meta:
        ordering = ("weekday", "floor__number", "id")
        constraints = [models.UniqueConstraint(fields=("employee", "weekday"), name="one_floor_per_employee_per_day")]


class Stay(models.Model):
    guest = models.ForeignKey(Guest, on_delete=models.PROTECT, related_name="stays")
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="stays")
    check_in = models.DateField()
    check_out = models.DateField(null=True, blank=True)
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ("-check_in", "-id")
        constraints = [models.CheckConstraint(
            condition=models.Q(check_out__isnull=True) | models.Q(check_out__gt=models.F("check_in")),
            name="reception_valid_stay_dates",
        )]
