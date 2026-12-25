from django.conf import settings
from django.db import models


class Car(models.Model):
    id_car = models.AutoField(primary_key=True)
    registration_number = models.CharField(max_length=15)
    make = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)
    owners = models.ManyToManyField(settings.AUTH_USER_MODEL, through='Ownership')

    def __str__(self):
        return f'{self.make} {self.model}'


class Ownership(models.Model):
    id_owner_car = models.AutoField(primary_key=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ownerships",
        null=True,
        blank=True,
    )
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="ownerships", null=True, blank=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)


class DriverLicense(models.Model):
    id_license = models.AutoField(primary_key=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="driver_licenses")
    license_number = models.CharField(max_length=10)
    license_type = models.CharField(max_length=10)
    issue_date = models.DateTimeField()
