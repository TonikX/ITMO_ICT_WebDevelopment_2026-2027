from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class CarOwner(AbstractUser):
    birth_date = models.DateField(null=True, blank=True)
    passport_number = models.CharField(max_length=20, unique=True)
    home_address = models.CharField(max_length=255)
    nationality = models.CharField(max_length=100)

    def __str__(self):
        return self.get_full_name() or self.username


class Car(models.Model):
    state_number = models.CharField(max_length=15)
    brand = models.CharField(max_length=20, null=True, blank=True)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)
    owners = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Ownership",
        related_name="cars",
    )

    def __str__(self):
        return f"{self.brand or ''} {self.model} ({self.state_number})".strip()


class Ownership(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ownerships",
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name="ownerships",
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.owner} — {self.car}"


class DriverLicense(models.Model):
    LICENSE_TYPES = (
        ("A", "A"),
        ("B", "B"),
        ("C", "C"),
        ("D", "D"),
        ("M", "M"),
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="driver_licenses",
    )
    license_number = models.CharField(max_length=10)
    license_type = models.CharField(
        max_length=10,
        choices=LICENSE_TYPES,
        null=True,
        blank=True,
    )
    issue_date = models.DateField()

    def __str__(self):
        return f"{self.license_number} ({self.license_type})"
