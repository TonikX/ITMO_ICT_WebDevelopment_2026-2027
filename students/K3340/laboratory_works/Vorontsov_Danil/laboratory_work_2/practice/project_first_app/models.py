from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class CarOwner(AbstractUser):
    REQUIRED_FIELDS = ["first_name", "last_name"]

    first_name = models.CharField("Имя", max_length=30)
    last_name = models.CharField("Фамилия", max_length=30)
    birth_date = models.DateField("Дата рождения", blank=True, null=True)
    passport_number = models.CharField("Номер паспорта", max_length=20, blank=True)
    address = models.CharField("Домашний адрес", max_length=200, blank=True)
    nationality = models.CharField("Национальность", max_length=50, blank=True)

    def __str__(self):
        return self.get_full_name() or self.username


class Car(models.Model):
    plate = models.CharField("Госномер", max_length=15, unique=True)
    brand = models.CharField("Марка", max_length=20)
    model = models.CharField("Модель", max_length=20)
    color = models.CharField("Цвет", max_length=30, blank=True)
    owners = models.ManyToManyField(settings.AUTH_USER_MODEL, through="Ownership", related_name="cars")

    class Meta:
        ordering = ["plate"]
        verbose_name = "автомобиль"
        verbose_name_plural = "автомобили"

    def __str__(self):
        return f"{self.brand} {self.model} ({self.plate})"


class Ownership(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE, verbose_name="Автомобиль")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Владелец")
    start_date = models.DateField("Начало владения")
    end_date = models.DateField("Конец владения", blank=True, null=True)

    class Meta:
        ordering = ["start_date"]
        verbose_name = "владение"
        verbose_name_plural = "периоды владения"

    def clean(self):
        if not (self.start_date and self.car_id and self.owner_id):
            return
        if self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "Дата окончания раньше даты начала."})
        periods = Ownership.objects.filter(
            Q(car_id=self.car_id) & (Q(end_date__gte=self.start_date) | Q(end_date__isnull=True))
        ).exclude(pk=self.pk)
        if self.end_date:
            periods = periods.filter(start_date__lte=self.end_date)
        if periods.exists():
            raise ValidationError("Этот автомобиль уже закреплён за владельцем в указанный период.")


class DriverLicense(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Владелец")
    number = models.CharField("Номер", max_length=10)
    category = models.CharField("Тип", max_length=10)
    issue_date = models.DateField("Дата выдачи")

    class Meta:
        verbose_name = "водительское удостоверение"
        verbose_name_plural = "водительские удостоверения"
