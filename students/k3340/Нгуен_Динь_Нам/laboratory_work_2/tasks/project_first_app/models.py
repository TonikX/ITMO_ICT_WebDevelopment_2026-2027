from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models

class CarOwner(AbstractUser):
    id = models.AutoField(primary_key=True)

    last_name = models.CharField("Фамилия", max_length=30)
    first_name = models.CharField("Имя", max_length=30)
    birth_date = models.DateTimeField(
        "Дата рождения",
        null=True,
        blank=True,
    )

    passport_number = models.CharField(
        "Номер паспорта",
        max_length=20,
        blank=True,
        default="",
    )

    home_address = models.CharField(
        "Домашний адрес",
        max_length=255,
        blank=True,
        default="",
    )

    nationality = models.CharField(
        "Национальность",
        max_length=50,
        blank=True,
        default="",
    )

    REQUIRED_FIELDS = ["first_name", "last_name"]

    def __str__(self):
        full_name = f"{self.last_name} {self.first_name}".strip()
        return full_name or self.username

class Car(models.Model):
    id = models.AutoField(primary_key=True)
    license_plate = models.CharField(max_length=15)
    brand = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)

    owners = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Ownership",
        related_name="cars",
        blank=True,
    )

    def __str__(self):
        return f"{self.license_plate} — {self.brand} {self.model}"

class Ownership(models.Model):
    id = models.AutoField(primary_key=True)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ownerships",
    )

    car = models.ForeignKey(
        Car,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ownerships",
    )

    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.owner} — {self.car}"


class DriverLicense(models.Model):
    LICENSE_TYPES = (
        ("A", "A"),
        ("A1", "A1"),
        ("B", "B"),
        ("B1", "B1"),
        ("BE", "BE"),
        ("C", "C"),
        ("C1", "C1"),
        ("CE", "CE"),
        ("C1E", "C1E"),
        ("D", "D"),
        ("D1", "D1"),
        ("DE", "DE"),
        ("D1E", "D1E"),
        ("M", "M"),
        ("Tm", "Tm"),
        ("Tb", "Tb"),
    )

    id = models.AutoField(primary_key=True)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="driver_licenses",
    )

    license_number = models.CharField(max_length=10)
    license_type = models.CharField(
        max_length=10,
        choices=LICENSE_TYPES,
    )
    issue_date = models.DateTimeField()

    def __str__(self):
        return f"{self.license_number} ({self.license_type})"