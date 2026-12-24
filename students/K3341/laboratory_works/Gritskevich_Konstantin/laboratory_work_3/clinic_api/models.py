from decimal import Decimal
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q, F
from django.utils import timezone


class User(AbstractUser):
    phone = models.CharField(max_length=30, blank=True)
    role = models.CharField(
        max_length=5,
        choices=[("admin", "Администратор"), ("staff", "Сотрудник")],
        blank=True,
    )


class Named(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        abstract = True
        ordering = ["name"]

    def __str__(self):
        return self.name


class Specialization(Named):
    pass


class Department(Named):
    pass


class ServiceCategory(Named):
    name = models.CharField(max_length=120, unique=True)


class Person(models.Model):
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    birth_date = models.DateField()
    sex = models.CharField(max_length=1, choices=[("M", "Мужской"), ("F", "Женский")])
    phone = models.CharField(max_length=30)

    class Meta:
        abstract = True
        ordering = ["last_name", "first_name", "middle_name", "pk"]

    @property
    def full_name(self):
        return f"{self.last_name} {self.first_name} {self.middle_name}".strip()

    def __str__(self):
        return self.full_name


class Doctor(Person):
    education = models.TextField()


class Patient(Person):
    address = models.CharField(max_length=255)
    passport_number = models.CharField(max_length=30, unique=True)
    card_number = models.CharField(max_length=30, unique=True)
    card_opened_on = models.DateField(default=timezone.localdate)


class EmploymentContract(models.Model):
    doctor = models.ForeignKey(Doctor, models.PROTECT, related_name="contracts")
    specialty = models.ForeignKey(
        Specialization, models.PROTECT, related_name="contracts"
    )
    contract_number = models.CharField(max_length=50, unique=True)
    signed_on = models.DateField()
    starts_on = models.DateField()
    ends_on = models.DateField(null=True, blank=True)
    terms = models.TextField(blank=True)

    class Meta:
        ordering = ["-starts_on", "pk"]
        constraints = [
            models.CheckConstraint(
                condition=Q(ends_on__gte=F("starts_on")), name="contract_dates"
            )
        ]

    def __str__(self):
        return f"{self.contract_number} · {self.doctor} · {self.specialty}"


class DoctorSchedule(models.Model):
    pk = models.CompositePrimaryKey("doctor_id", "weekday")
    doctor = models.ForeignKey(Doctor, models.CASCADE, related_name="schedules")
    weekday = models.PositiveSmallIntegerField()
    starts_at = models.TimeField()
    ends_at = models.TimeField()

    class Meta:
        ordering = ["doctor_id", "weekday"]
        constraints = [
            models.CheckConstraint(
                condition=Q(weekday__range=(1, 7), starts_at__lt=F("ends_at")),
                name="workday_hours",
            )
        ]


class Cabinet(models.Model):
    department = models.ForeignKey(Department, models.PROTECT, related_name="cabinets")
    responsible_doctor = models.ForeignKey(
        Doctor, models.PROTECT, related_name="cabinets"
    )
    number = models.CharField(max_length=20, unique=True)
    working_hours = models.CharField(max_length=100)
    internal_phone = models.CharField(max_length=20)

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return self.number


class Diagnosis(models.Model):
    icd10_code = models.CharField(max_length=10, primary_key=True)
    name = models.CharField(max_length=255)

    class Meta:
        ordering = ["icd10_code"]

    def __str__(self):
        return f"{self.pk} · {self.name}"


def price():
    return models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )


class MedicalService(models.Model):
    category = models.ForeignKey(
        ServiceCategory, models.PROTECT, related_name="services"
    )
    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=200)
    current_price = price()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]
        constraints = [
            models.CheckConstraint(
                condition=Q(current_price__gt=0), name="positive_price"
            )
        ]

    def __str__(self):
        return f"{self.code} · {self.name}"


class Appointment(models.Model):
    patient = models.ForeignKey(Patient, models.PROTECT, related_name="appointments")
    contract = models.ForeignKey(
        EmploymentContract, models.PROTECT, related_name="appointments"
    )
    cabinet = models.ForeignKey(Cabinet, models.PROTECT, related_name="appointments")
    diagnosis = models.ForeignKey(
        Diagnosis,
        models.PROTECT,
        related_name="appointments",
        db_column="diagnosis_code",
    )
    visited_at = models.DateTimeField()
    patient_condition = models.TextField()
    recommendations = models.TextField()
    services = models.ManyToManyField(
        MedicalService, through="AppointmentService", related_name="appointments"
    )

    class Meta:
        ordering = ["-visited_at", "-pk"]

    @property
    def total_cost(self):
        return sum(
            (
                line.quantity * line.unit_price
                for line in self.appointment_services.all()
            ),
            Decimal("0.00"),
        )


class AppointmentService(models.Model):
    pk = models.CompositePrimaryKey("appointment_id", "service_id")
    appointment = models.ForeignKey(
        Appointment, models.CASCADE, related_name="appointment_services"
    )
    service = models.ForeignKey(MedicalService, models.PROTECT, related_name="lines")
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = price()

    class Meta:
        ordering = ["appointment_id", "service_id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0, unit_price__gt=0), name="positive_line"
            )
        ]


class Payment(models.Model):
    appointment = models.OneToOneField(
        Appointment, models.PROTECT, primary_key=True, related_name="payment"
    )
    paid_at = models.DateTimeField(default=timezone.now)
    method = models.CharField(
        max_length=8,
        choices=[("cash", "Наличные"), ("card", "Карта"), ("transfer", "Перевод")],
    )

    class Meta:
        ordering = ["-paid_at", "pk"]
