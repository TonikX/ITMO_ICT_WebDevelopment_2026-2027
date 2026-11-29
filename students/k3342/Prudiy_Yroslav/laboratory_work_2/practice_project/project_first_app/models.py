from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    birth_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Дата рождения",
    )
    passport_number = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Номер паспорта",
    )
    home_address = models.TextField(
        verbose_name="Домашний адрес",
    )
    nationality = models.CharField(
        max_length=100,
        verbose_name="Национальность",
    )

    REQUIRED_FIELDS = [
        "email",
        "passport_number",
        "home_address",
        "nationality",
    ]

    def __str__(self):
        return self.get_full_name() or self.username


class Car(models.Model):
    license_plate = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Государственный номер",
    )
    brand = models.CharField(
        max_length=100,
        verbose_name="Марка",
    )
    model = models.CharField(
        max_length=100,
        verbose_name="Модель",
    )
    color = models.CharField(
        max_length=50,
        verbose_name="Цвет",
    )
    owners = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Ownership",
        related_name="cars",
        verbose_name="Владельцы",
    )

    def __str__(self):
        return f"{self.brand} {self.model} ({self.license_plate})"


class Ownership(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ownerships",
        verbose_name="Владелец",
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name="ownerships",
        verbose_name="Автомобиль",
    )
    start_date = models.DateField(
        verbose_name="Дата начала владения",
    )
    end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Дата окончания владения",
    )

    class Meta:
        ordering = ["-start_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "car", "start_date"],
                name="unique_ownership_period_start",
            ),
        ]

    def __str__(self):
        return f"{self.owner} — {self.car}"


class DriverLicense(models.Model):
    class LicenseType(models.TextChoices):
        A = "A", "Категория A"
        B = "B", "Категория B"
        C = "C", "Категория C"
        D = "D", "Категория D"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="driver_licenses",
        verbose_name="Владелец",
    )
    license_number = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Номер удостоверения",
    )
    license_type = models.CharField(
        max_length=1,
        choices=LicenseType.choices,
        verbose_name="Категория",
    )
    issue_date = models.DateField(
        verbose_name="Дата выдачи",
    )

    def __str__(self):
        return f"{self.license_number} ({self.license_type})"