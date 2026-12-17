from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.db.models import F, Q
from django.utils import timezone

from .fields import PostgresCharField


def years_between(start, day):
    return day.year - start.year - ((day.month, day.day) < (start.month, start.day))


class DriverClass(models.Model):
    class_number = models.PositiveSmallIntegerField(primary_key=True, choices=[(n, str(n)) for n in (1, 2, 3)])
    description = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = "driver_class"

    def __str__(self):
        return f"Класс {self.class_number}"


class PayRate(models.Model):
    pay_rate_id = models.AutoField(primary_key=True)
    driver_class = models.ForeignKey(DriverClass, db_column="class_number", on_delete=models.CASCADE, related_name="rates")
    min_years = models.PositiveSmallIntegerField()
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])

    class Meta:
        db_table = "pay_rate"
        constraints = [
            models.UniqueConstraint(fields=["driver_class", "min_years"], name="ak_pay_rate_class_min_years"),
            models.CheckConstraint(condition=Q(amount__gt=0), name="chk_pay_rate_amount"),
        ]

    def __str__(self):
        return f"{self.driver_class}, стаж от {self.min_years} лет — {self.amount}"


class BusType(models.Model):
    bus_type_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50, unique=True)
    capacity = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        db_table = "bus_type"
        constraints = [models.CheckConstraint(condition=Q(capacity__gt=0), name="chk_bus_capacity")]

    def __str__(self):
        return self.name


class Bus(models.Model):
    bus_id = models.AutoField(primary_key=True)
    plate = models.CharField(max_length=9, unique=True, validators=[
        RegexValidator(r"^([АВЕКМНОРСТУХ]\d{3}[АВЕКМНОРСТУХ]{2}|[АВЕКМНОРСТУХ]{2}\d{3})\d{2,3}$",
                       "Введите госномер, например А123ВС78 или АВ12378.")
    ])
    bus_type = models.ForeignKey(BusType, on_delete=models.PROTECT, related_name="buses")
    retired_on = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "bus"

    def __str__(self):
        return self.plate

    def clean(self):
        if self.pk and self.retired_on and WorkSchedule.objects.filter(
            Q(planned_bus=self) | Q(actual_bus=self), date__gte=self.retired_on
        ).exists():
            raise ValidationError({"retired_on": "Проверьте смены начиная с даты списания."})


class Route(models.Model):
    route_id = models.AutoField(primary_key=True)
    route_number = models.CharField(max_length=5, unique=True)
    start_stop = models.CharField(max_length=100)
    end_stop = models.CharField(max_length=100)
    opens_at = models.TimeField()
    closes_at = models.TimeField()
    interval_minutes = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    duration_minutes = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    scheduled_buses = models.ManyToManyField(
        Bus, through="WorkSchedule", through_fields=("route", "planned_bus"), related_name="scheduled_routes"
    )

    class Meta:
        db_table = "route"
        constraints = [
            models.CheckConstraint(condition=Q(closes_at__gt=F("opens_at")), name="chk_route_times",
                                   violation_error_message="Окончание движения должно быть позже начала."),
            models.CheckConstraint(condition=Q(interval_minutes__gt=0, duration_minutes__gt=0), name="chk_route_minutes"),
        ]

    def __str__(self):
        return f"№{self.route_number}: {self.start_stop} — {self.end_stop}"


class Driver(models.Model):
    employee_number = models.AutoField(primary_key=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    last_name = models.CharField(max_length=50)
    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True, null=True)
    birth_date = models.DateField()
    passport_series = PostgresCharField(sql_type="char(4)", max_length=4, validators=[RegexValidator(r"^[0-9]{4}$")])
    passport_number = PostgresCharField(sql_type="char(6)", max_length=6, validators=[RegexValidator(r"^[0-9]{6}$")])
    issued_on = models.DateField()
    issued_by = models.CharField(max_length=150)
    driver_class = models.ForeignKey(
        DriverClass, db_column="class_number", on_delete=models.PROTECT, related_name="drivers", db_index=False
    )
    experience_from = models.DateField()
    dismissed_on = models.DateField(null=True, blank=True)
    bus = models.ForeignKey(Bus, on_delete=models.PROTECT, related_name="drivers")
    route = models.ForeignKey(Route, on_delete=models.PROTECT, related_name="drivers", db_index=False)

    class Meta:
        db_table = "driver"
        indexes = [
            models.Index(fields=["route"], name="ix_driver_route"),
            models.Index(fields=["driver_class"], name="ix_driver_class"),
        ]
        constraints = [
            models.UniqueConstraint(fields=["passport_series", "passport_number"], name="ak_driver_passport"),
            models.CheckConstraint(condition=Q(dismissed_on__gte=F("experience_from")), name="chk_driver_employment_dates",
                                   violation_error_message="Увольнение указано раньше начала стажа."),
            models.CheckConstraint(
                condition=Q(issued_on__gte=models.Func(F("birth_date"), template="(%(expressions)s + interval '14 years')",
                                                       output_field=models.DateField())),
                name="chk_driver_passport_issue_age", violation_error_message="На дату выдачи паспорта требуется возраст от 14 лет.",
            ),
        ]

    def __str__(self):
        return f"{self.last_name} {self.first_name} (№{self.employee_number})"

    def clean(self):
        today = timezone.localdate()
        if self.birth_date and years_between(self.birth_date, today) < 21:
            raise ValidationError({"birth_date": "Возраст водителя должен быть не менее 21 года."})
        if self.issued_on and self.issued_on > today:
            raise ValidationError({"issued_on": "Дата выдачи паспорта ещё не наступила."})
        if self.birth_date and self.experience_from and not self.birth_date < self.experience_from <= today:
            raise ValidationError({"experience_from": "Проверьте дату начала стажа."})
        if self.pk and self.dismissed_on and WorkSchedule.objects.filter(
            Q(planned_driver=self) | Q(actual_driver=self), date__gte=self.dismissed_on
        ).exists():
            raise ValidationError({"dismissed_on": "Проверьте смены начиная с даты увольнения."})

    @property
    def experience_years(self):
        today = timezone.localdate()
        return years_between(self.experience_from, min(self.dismissed_on or today, today))

    @property
    def salary(self):
        rates = self.driver_class.rates.filter(min_years__lte=self.experience_years)
        return rates.order_by("-min_years").values_list("amount", flat=True).first()


class WorkSchedule(models.Model):
    class Result(models.TextChoices):
        PLANNED = "planned", "Запланирована"
        OPERATED = "operated", "Выполнена"
        CANCELLED = "cancelled", "Отменена"

    schedule_id = models.AutoField(primary_key=True)
    date = models.DateField()
    shift_number = models.PositiveSmallIntegerField(choices=[(1, "Первая"), (2, "Вторая")])
    route = models.ForeignKey(Route, on_delete=models.PROTECT, related_name="shifts")
    planned_driver = models.ForeignKey(Driver, on_delete=models.PROTECT, related_name="planned_shifts")
    planned_bus = models.ForeignKey(Bus, on_delete=models.PROTECT, related_name="planned_shifts")
    result = PostgresCharField(sql_type="shift_result", max_length=9, choices=Result,
                               default=Result.PLANNED, db_default=Result.PLANNED)
    actual_driver = models.ForeignKey(Driver, on_delete=models.PROTECT, null=True, blank=True, related_name="actual_shifts")
    actual_bus = models.ForeignKey(Bus, on_delete=models.PROTECT, null=True, blank=True, related_name="actual_shifts")

    class Meta:
        db_table = "work_schedule"
        ordering = ["date", "shift_number", "pk"]
        indexes = [models.Index(fields=["route", "date"], name="ix_schedule_route_date")]
        constraints = [
            models.UniqueConstraint(fields=["date", "shift_number", field], name=f"ak_schedule_{field}_shift")
            for field in ("planned_driver", "planned_bus", "actual_driver", "actual_bus")
        ] + [
            models.CheckConstraint(
                condition=(Q(result="operated", actual_driver__isnull=False, actual_bus__isnull=False)
                           | Q(result__in=["planned", "cancelled"], actual_driver__isnull=True, actual_bus__isnull=True)),
                name="chk_schedule_actual_assignment",
                violation_error_message="Фактические водитель и автобус указываются только для выполненной смены и обязательны для неё.",
            )
        ]

    def __str__(self):
        return f"{self.date}, смена {self.shift_number}, {self.route}"

    def clean(self):
        if not self.date:
            return
        for bus in (getattr(self, "planned_bus", None), self.actual_bus):
            if bus and bus.retired_on and self.date >= bus.retired_on:
                raise ValidationError("На дату смены автобус списан.")
        for driver in (getattr(self, "planned_driver", None), self.actual_driver):
            if driver and (self.date < driver.experience_from or (driver.dismissed_on and self.date >= driver.dismissed_on)):
                raise ValidationError("На дату смены водитель не работает.")


class ServiceAbsence(models.Model):
    class Reason(models.TextChoices):
        BREAKDOWN = "breakdown", "Неисправность"
        NO_DRIVER = "no_driver", "Отсутствие водителя"

    absence_id = models.AutoField(primary_key=True)
    schedule = models.OneToOneField(WorkSchedule, on_delete=models.PROTECT, related_name="absence")
    reason = PostgresCharField(sql_type="absence_reason", max_length=9, choices=Reason)
    driver = models.ForeignKey(Driver, db_column="employee_number", on_delete=models.PROTECT, null=True, blank=True)
    note = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        db_table = "service_absence"
        constraints = [
            models.CheckConstraint(condition=~Q(reason="no_driver") | Q(driver__isnull=False), name="chk_absence_driver",
                                   violation_error_message="Укажите отсутствующего водителя."),
        ]

    def __str__(self):
        return f"{self.schedule} — {self.get_reason_display()}"
