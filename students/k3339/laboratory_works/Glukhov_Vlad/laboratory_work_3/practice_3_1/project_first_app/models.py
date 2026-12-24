from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    passport_number = models.CharField("номер паспорта", max_length=30, blank=True)
    home_address = models.CharField("домашний адрес", max_length=240, blank=True)
    nationality = models.CharField("национальность", max_length=100, blank=True)


class Owner(models.Model):
    first_name = models.CharField("имя", max_length=80)
    last_name = models.CharField("фамилия", max_length=80)
    birth_date = models.DateField("дата рождения")
    account = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Car(models.Model):
    plate = models.CharField("госномер", max_length=20, unique=True)
    brand = models.CharField("марка", max_length=60)
    model = models.CharField("модель", max_length=60)
    color = models.CharField("цвет", max_length=40)
    owners = models.ManyToManyField(Owner, through="Ownership", related_name="cars")

    def __str__(self):
        return f"{self.brand} {self.model} · {self.plate}"


class Ownership(models.Model):
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="ownerships")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="ownerships")
    started_on = models.DateField("начало владения")
    ended_on = models.DateField("конец владения", null=True, blank=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(ended_on__isnull=True) | models.Q(ended_on__gt=models.F("started_on")), name="valid_car_ownership_dates")]

    def __str__(self):
        return f"{self.owner} · {self.car}"


class DrivingLicense(models.Model):
    owner = models.OneToOneField(Owner, on_delete=models.CASCADE, related_name="license")
    number = models.CharField(max_length=24, unique=True)
    issued_on = models.DateField()
    category = models.CharField(max_length=5, default="B")

    def __str__(self):
        return self.number
