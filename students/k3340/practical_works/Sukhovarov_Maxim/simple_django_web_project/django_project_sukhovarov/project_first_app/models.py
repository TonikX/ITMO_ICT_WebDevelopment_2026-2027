from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class Owner(AbstractUser):
    last_name = models.CharField(max_length=30, verbose_name="Фамилия")
    first_name = models.CharField(max_length=30, verbose_name="Имя")
    birth_date = models.DateTimeField(
        null=True, blank=True, verbose_name="Дата рождения"
    )
    passport_number = models.CharField(
        max_length=20, blank=True, verbose_name="Номер паспорта"
    )
    home_address = models.CharField(
        max_length=255, blank=True, verbose_name="Домашний адрес"
    )
    nationality = models.CharField(
        max_length=80, blank=True, verbose_name="Национальность"
    )

    def __str__(self):
        return f"{self.last_name} {self.first_name}".strip() or self.username


class Car(models.Model):
    registration_number = models.CharField(max_length=15)
    brand = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)

    owners = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through="Ownership", related_name="cars"
    )

    def __str__(self):
        return f"{self.brand} {self.model}"


class Ownership(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    car = models.ForeignKey(Car, on_delete=models.CASCADE)

    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.owner} — {self.car}"


class DriverLicense(models.Model):
    LICENSE_TYPES = [
        ("A", "A"),
        ("B", "B"),
        ("C", "C"),
        ("D", "D"),
        ("M", "M"),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    license_number = models.CharField(max_length=10)
    license_type = models.CharField(max_length=10, choices=LICENSE_TYPES)
    issue_date = models.DateTimeField()

    def __str__(self):
        return self.license_number
