from django.conf import settings
from django.db import models

class Owner(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='owner_profile'
    )
    birth_date = models.DateTimeField(null=True, blank=True)
    passport_number = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    cars = models.ManyToManyField(
        'Car',
        through='Ownership',
        related_name='owners'
    )

    def __str__(self):
        return f"{self.user.last_name} {self.user.first_name}"

class Car(models.Model):
    id = models.AutoField(primary_key=True)
    plate_number = models.CharField(max_length=15)
    brand = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)

    def __str__(self):
        return f"{self.brand} {self.model} ({self.plate_number})"

class Ownership(models.Model):
    id = models.AutoField(primary_key=True)

    owner = models.ForeignKey(
        Owner,
        on_delete=models.SET_NULL,
        related_name='ownerships',
        null=True,
        blank=True
    )

    car = models.ForeignKey(
        Car,
        on_delete=models.SET_NULL,
        related_name='ownerships',
        null=True,
        blank=True
    )

    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.owner} - {self.car}"

class DriverLicense(models.Model):
    id = models.AutoField(primary_key=True)

    owner = models.ForeignKey(
        Owner,
        on_delete=models.CASCADE,
        related_name='driver_licenses'
    )

    license_number = models.CharField(max_length=10)
    license_type = models.CharField(max_length=10)
    issue_date = models.DateTimeField()

    def __str__(self):
        return self.license_number
