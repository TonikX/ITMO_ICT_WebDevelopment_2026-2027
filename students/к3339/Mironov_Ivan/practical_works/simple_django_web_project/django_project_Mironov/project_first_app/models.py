from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser

class CarOwner(AbstractUser):
    id_owner = models.AutoField(primary_key=True)
    birth_date = models.DateField()
    passport_number = models.CharField(max_length=20)
    home_address = models.CharField(max_length=255)
    nationality = models.CharField(max_length=100)

    cars = models.ManyToManyField(
        'Car',
        through='Ownership',
        related_name='owners'
    )

    REQUIRED_FIELDS = [
        'email',
        'birth_date',
        'passport_number',
        'home_address',
        'nationality',
    ]

    def __str__(self):
        return f'{self.last_name} {self.first_name}'

    class Meta:
        verbose_name = 'Car owner'
        verbose_name_plural = 'Car owners'

class Car(models.Model):
    id_car = models.AutoField(primary_key=True)
    license_plate = models.CharField(max_length=15)
    brand = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)

    def __str__(self):
        return f'{self.brand} {self.model} ({self.license_plate})'

class Ownership(models.Model):
    id_owner_car = models.AutoField(primary_key=True)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='id_owner',
        null=True,
        blank=True
    )

    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        db_column='id_car',
        null=True,
        blank=True
    )

    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f'{self.owner} - {self.car}'

class DrivingLicense(models.Model):
    LICENSE_TYPES = [
        ('A', 'A'),
        ('B', 'B'),
        ('C', 'C'),
        ('D', 'D'),
        ('BE', 'BE'),
        ('CE', 'CE'),
        ('DE', 'DE'),
        ('M', 'M'),
    ]

    id_driver_license = models.AutoField(primary_key=True)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='id_owner',
        null=True,
        blank=True
    )

    license_number = models.CharField(max_length=10)
    license_type = models.CharField(max_length=10, choices=LICENSE_TYPES)
    issue_date = models.DateTimeField()

    def __str__(self):
        return self.license_number

