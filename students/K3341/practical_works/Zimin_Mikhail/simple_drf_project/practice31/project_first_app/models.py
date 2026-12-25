from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class CarOwner(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="car_owner",
    )

    def __str__(self):
        return self.user.get_full_name() or self.user.username

class Car(models.Model):
    plate_number = models.CharField(max_length=15)
    brand = models.CharField(max_length=20)
    model_name = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)
    owners = models.ManyToManyField(
        CarOwner,
        through="Ownership",
        related_name="cars",
    )
    def __str__(self):
        return f"{self.brand} {self.model_name} ({self.plate_number})"


class Ownership(models.Model):
    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE, related_name="ownerships")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="ownerships")
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)

class DriverLicense(models.Model):
    CATEGORY_CHOICES = [
        ("A", "Категория A"),
        ("B", "Категория B"),
        ("C", "Категория C"),
        ("D", "Категория D"),
    ]

    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE, related_name="licenses")
    number = models.CharField(max_length=10)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES)
    issued_at = models.DateTimeField()

    def __str__(self):
        return self.number

class User(AbstractUser):
    birth_date = models.DateTimeField(null=True, blank=True)
    passport_number = models.CharField(max_length=20, blank=True)
    home_address = models.CharField(max_length=255, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
