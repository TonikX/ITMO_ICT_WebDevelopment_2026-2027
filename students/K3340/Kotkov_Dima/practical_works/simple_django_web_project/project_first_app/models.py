from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError


class Owner(AbstractUser):
    passport = models.CharField("Номер паспорта", max_length=20, blank=True)
    address = models.CharField("Домашний адрес", max_length=200, blank=True)
    nationality = models.CharField("Национальность", max_length=60, blank=True)
    birth = models.DateField("Дата рождения", blank=True, null=True)

    def __str__(self):
        return self.get_full_name() or self.username


class License(models.Model):
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="licenses")
    number = models.CharField("Удостоверение", max_length=10, unique=True)
    category = models.CharField("Категория", max_length=10)
    issued = models.DateTimeField("Выдано")


class Car(models.Model):
    plate = models.CharField("Госномер", max_length=15, unique=True)
    brand = models.CharField("Марка", max_length=20)
    model = models.CharField("Модель", max_length=20)
    color = models.CharField("Цвет", max_length=30, blank=True)
    owners = models.ManyToManyField(Owner, through="Ownership", related_name="cars")

    def __str__(self):
        return f"{self.brand} {self.model} · {self.plate}"


class Ownership(models.Model):
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE)
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    start = models.DateTimeField("Начало")
    end = models.DateTimeField("Окончание", null=True, blank=True)

    def clean(self):
        if not self.start or not self.car_id:
            return
        if self.end and self.end <= self.start:
            raise ValidationError("Окончание должно быть позже начала.")
        periods = Ownership.objects.filter(car=self.car).exclude(pk=self.pk)
        if self.end:
            periods = periods.filter(start__lt=self.end)
        if periods.filter(models.Q(end=None) | models.Q(end__gt=self.start)).exists():
            raise ValidationError("Периоды владения пересекаются.")
