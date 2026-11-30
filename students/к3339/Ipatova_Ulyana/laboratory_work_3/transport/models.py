
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# Тип автобуса
class BusType(models.Model):
    bus_type_id = models.AutoField(primary_key=True)
    type_name = models.CharField(max_length=100, unique=True)
    capacity = models.PositiveIntegerField()

    class Meta:
        db_table = "bus_type"

    def __str__(self):
        return self.type_name


# Автобус
class Bus(models.Model):
    bus_id = models.AutoField(primary_key=True)
    registration_number = models.CharField(max_length=20, unique=True)
    arrival_date = models.DateField()
    write_off_date = models.DateField(null=True, blank=True)

    bus_type = models.ForeignKey(
        BusType,
        on_delete=models.PROTECT,
        related_name="buses"
    )

    class Meta:
        db_table = "bus"

    def __str__(self):
        return self.registration_number


# Маршрут
class Route(models.Model):
    route_id = models.AutoField(primary_key=True)
    route_number = models.PositiveIntegerField(unique=True)
    start_point = models.CharField(max_length=150)
    end_point = models.CharField(max_length=150)
    service_start_time = models.TimeField()
    service_end_time = models.TimeField()
    interval_minutes = models.PositiveIntegerField()
    duration_minutes = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "route"

    def __str__(self):
        return f"Маршрут №{self.route_number}"


# Паспортные данные водителя
class PassportDriver(models.Model):
    passport_id = models.AutoField(primary_key=True)
    passport_series = models.CharField(max_length=10)
    passport_number = models.CharField(max_length=20)
    passport_issue_date = models.DateField()
    passport_issued_by = models.CharField(max_length=255)

    class Meta:
        db_table = "passport_driver"
        unique_together = ("passport_series", "passport_number")

    def __str__(self):
        return f"Паспорт №{self.passport_id}"


# Класс водителя
class DriverClass(models.Model):
    class_id = models.AutoField(primary_key=True)
    class_name = models.CharField(max_length=30, unique=True)

    class Meta:
        db_table = "driver_class"

    def __str__(self):
        return self.class_name


# Водитель
class Driver(models.Model):
    driver_id = models.AutoField(primary_key=True)
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    birth_date = models.DateField()
    employment_date = models.DateField()
    experience_months_before_employment = models.PositiveIntegerField(default=0)
    dismissal_date = models.DateField(null=True, blank=True)

    passport = models.OneToOneField(
        PassportDriver,
        on_delete=models.PROTECT,
        related_name="driver"
    )

    driver_class = models.ForeignKey(
        DriverClass,
        on_delete=models.PROTECT,
        related_name="drivers",
        db_column="class_id"
    )

    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        related_name="driver",
        null=True,
        blank=True
    )

    routes = models.ManyToManyField(
        Route,
        through="DriverAssignment",
        related_name="drivers"
    )

    class Meta:
        db_table = "driver"

    # Складывает предыдущий стаж и полные месяцы работы, ограничивая расчёт датой увольнения.
    def calculate_total_experience(self, as_of_date=None):
        if as_of_date is None:
            as_of_date = timezone.localdate()
        end_date = as_of_date
        if self.dismissal_date is not None and self.dismissal_date < end_date:
            end_date = self.dismissal_date
        months = (end_date.year - self.employment_date.year) * 12
        months += end_date.month - self.employment_date.month
        if end_date.day < self.employment_date.day:
            months -= 1
        if months < 0:
            months = 0
        return self.experience_months_before_employment + months

    # Находит тариф своего класса, включающий общий стаж на указанную дату.
    def calculate_monthly_salary(self, as_of_date=None):
        total_experience = self.calculate_total_experience(as_of_date)
        tariffs = SalaryTariff.objects.filter(driver_class_id=self.driver_class_id)
        for tariff in tariffs:
            if total_experience >= tariff.experience_from_month:
                if tariff.experience_to_month is None or total_experience <= tariff.experience_to_month:
                    return tariff.monthly_salary
        return None

    def __str__(self):
        return f"{self.last_name} {self.first_name} {self.middle_name}"


# Тариф оклада
class SalaryTariff(models.Model):
    tariff_id = models.AutoField(primary_key=True)
    experience_from_month = models.PositiveIntegerField()
    experience_to_month = models.PositiveIntegerField(null=True, blank=True)
    monthly_salary = models.DecimalField(max_digits=12, decimal_places=2)

    driver_class = models.ForeignKey(
        DriverClass,
        on_delete=models.PROTECT,
        related_name="salary_tariffs",
        db_column="class_id"
    )

    class Meta:
        db_table = "salary_tariff"

    def __str__(self):
        return f"{self.driver_class} - {self.monthly_salary} руб."



# Закрепление водителя за автобусом и маршрутом
class DriverAssignment(models.Model):
    assignment_id = models.AutoField(primary_key=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    driver = models.ForeignKey(
        Driver,
        on_delete=models.PROTECT,
        related_name="assignments"
    )

    bus = models.ForeignKey(
        Bus,
        on_delete=models.PROTECT,
        related_name="assignments"
    )

    route = models.ForeignKey(
        Route,
        on_delete=models.PROTECT,
        related_name="assignments"
    )

    class Meta:
        db_table = "driver_assignment"

    def __str__(self):
        return f"{self.driver} - {self.bus} - {self.route}"


# Рабочая смена
class WorkShift(models.Model):

    STATUS_CHOICES = [ #допустимые значения статуса 
        ("planned", "Запланирована"),
        ("completed", "Выполнена"),
        ("cancelled", "Отменена"),
    ]

    REASON_CHOICES = [ #допустимые причины отклонений 
        ("bus_breakdown", "Неисправность автобуса"),
        ("driver_absence", "Отсутствие водителя"),
        ("other", "Другая причина"),
    ]

    shift_id = models.AutoField(primary_key=True)
    planned_start_at = models.DateTimeField()
    planned_end_at = models.DateTimeField()

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="planned"
    )

    deviation_reason = models.CharField(
        max_length=30,
        choices=REASON_CHOICES,
        blank=True
    )

    assignment = models.ForeignKey(
        DriverAssignment,
        on_delete=models.PROTECT,
        related_name="shifts"
    )

    actual_driver = models.ForeignKey(
        Driver,
        on_delete=models.PROTECT,
        related_name="actual_shifts",
        null=True,
        blank=True
    )

    actual_bus = models.ForeignKey(
        Bus,
        on_delete=models.PROTECT,
        related_name="actual_shifts",
        null=True,
        blank=True
    )

    class Meta:
        db_table = "work_shift"

    def __str__(self):
        return f"Смена №{self.shift_id}"

