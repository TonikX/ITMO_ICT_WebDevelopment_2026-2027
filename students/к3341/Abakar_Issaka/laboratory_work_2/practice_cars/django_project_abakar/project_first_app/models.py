from django.contrib.auth.models import AbstractUser
from django.db import models


class CarOwner(AbstractUser):
    """Владелец автомобиля = пользователь системы (практика 2.3)."""
    birth_date = models.DateField(null=True, blank=True)
    passport_number = models.CharField(max_length=20, blank=True)
    home_address = models.CharField(max_length=255, blank=True)
    nationality = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f'{self.last_name} {self.first_name}'.strip() or self.username


class Car(models.Model):
    state_number = models.CharField(max_length=15, unique=True)
    brand = models.CharField(max_length=20)
    model_name = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)
    owners = models.ManyToManyField(CarOwner, through='Ownership')

    def __str__(self):
        return f'{self.brand} {self.model_name} ({self.state_number})'


class Ownership(models.Model):
    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE)
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f'{self.owner} - {self.car}'


class DriverLicense(models.Model):
    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE)
    license_number = models.CharField(max_length=10)
    license_type = models.CharField(max_length=10)
    issue_date = models.DateField()

    def __str__(self):
        return self.license_number