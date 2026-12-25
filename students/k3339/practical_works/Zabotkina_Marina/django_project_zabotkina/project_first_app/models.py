from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class CarOwner(AbstractUser):
    birth_date = models.DateTimeField(null=True, blank=True)
    passport_number = models.CharField(max_length=20, null=True, blank=True)
    home_address = models.CharField(max_length=200, null=True, blank=True)
    nationality = models.CharField(max_length=50, null=True, blank=True)
    cars = models.ManyToManyField("Car", through="Ownership", related_name="owners")

    def __str__(self):
        return f"{self.last_name} {self.first_name}".strip() or self.username


class Car(models.Model):
    car_number = models.CharField(max_length=15)
    brand = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)

    def __str__(self):
        return f"{self.brand} {self.model} ({self.car_number})"


class Ownership(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name="ownerships")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, null=True, blank=True, related_name="ownerships")
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.owner} - {self.car}"


class DriverLicense(models.Model):
    LICENSE_TYPES = [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="licenses")
    license_number = models.CharField(max_length=10)
    license_type = models.CharField(max_length=10, choices=LICENSE_TYPES)
    issue_date = models.DateTimeField()

    def __str__(self):
        return f"№{self.license_number} ({self.owner})"