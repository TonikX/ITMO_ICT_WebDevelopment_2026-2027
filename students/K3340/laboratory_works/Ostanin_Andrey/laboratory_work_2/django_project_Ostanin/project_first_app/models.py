from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    passport_number = models.CharField(max_length=20, verbose_name="Номер паспорта")
    home_address = models.CharField(max_length=200, verbose_name="Домашний адрес")
    nationality = models.CharField(max_length=50, verbose_name="Национальность")

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

class DriverLicense(models.Model):
    car_owner = models.ForeignKey(User, on_delete=models.CASCADE)
    number = models.CharField(max_length=10)
    type = models.CharField(max_length=10)
    date_release = models.DateTimeField()

class Car(models.Model):
    license_plate = models.CharField(max_length=15)
    mark = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30)
    owners = models.ManyToManyField(User, through='Ownership')

    def __str__(self):
        return f'{self.mark} {self.model} ({self.license_plate})'

class Ownership(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    date_start = models.DateTimeField()
    date_end = models.DateTimeField(null=True, blank=True)