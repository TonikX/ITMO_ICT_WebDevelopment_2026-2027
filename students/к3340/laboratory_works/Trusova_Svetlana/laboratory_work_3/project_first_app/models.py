from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q


class CarOwner(AbstractUser):
    birth_date = models.DateField("дата рождения", blank=True, null=True)
    passport_number = models.CharField("номер паспорта", max_length=24, blank=True, null=True, unique=True)
    home_address = models.CharField("домашний адрес", max_length=250, blank=True)
    nationality = models.CharField("национальность", max_length=80, blank=True)

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    class Meta:
        ordering = ["last_name", "first_name", "pk"]
        verbose_name = "владелец автомобиля"
        verbose_name_plural = "владельцы автомобилей"

    def __str__(self):
        return self.display_name


class Car(models.Model):
    license_plate = models.CharField("госномер", max_length=15, unique=True)
    brand = models.CharField("марка", max_length=50)
    model = models.CharField("модель", max_length=50)
    color = models.CharField("цвет", max_length=50)
    owners = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through="Ownership", related_name="cars",
    )

    class Meta:
        ordering = ["brand", "model", "license_plate"]
        verbose_name = "автомобиль"
        verbose_name_plural = "автомобили"

    def __str__(self):
        return f"{self.brand} {self.model} · {self.license_plate}"


class DrivingLicense(models.Model):
    class Category(models.TextChoices):
        A = "A", "A — мотоциклы"
        B = "B", "B — легковые автомобили"
        C = "C", "C — грузовые автомобили"
        D = "D", "D — автобусы"
        BE = "BE", "BE — легковые автомобили с прицепом"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="владелец", related_name="driving_licenses",
        on_delete=models.CASCADE,
    )
    number = models.CharField("номер удостоверения", max_length=24, unique=True)
    category = models.CharField("категория", max_length=2, choices=Category.choices)
    issued_on = models.DateField("дата выдачи")

    class Meta:
        verbose_name = "водительское удостоверение"
        verbose_name_plural = "водительские удостоверения"

    def __str__(self):
        return self.number


class Ownership(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="владелец", related_name="ownerships",
        on_delete=models.CASCADE,
    )
    car = models.ForeignKey(
        Car, verbose_name="автомобиль", related_name="ownerships", on_delete=models.CASCADE,
    )
    started_on = models.DateField("дата начала владения")
    ended_on = models.DateField("дата продажи", null=True, blank=True)

    class Meta:
        ordering = ["started_on", "pk"]
        verbose_name = "период владения"
        verbose_name_plural = "периоды владения"
        constraints = [
            models.CheckConstraint(
                check=Q(ended_on__isnull=True) | Q(ended_on__gt=F("started_on")),
                name="car_ownership_date_order",
            ),
        ]

    def clean(self):
        super().clean()
        if self.ended_on and self.started_on and self.ended_on <= self.started_on:
            raise ValidationError({"ended_on": "Дата продажи должна быть позже даты покупки."})
        if not self.car_id or not self.started_on:
            return
        periods = Ownership.objects.filter(car_id=self.car_id).exclude(pk=self.pk)
        periods = periods.filter(Q(ended_on__isnull=True) | Q(ended_on__gt=self.started_on))
        if self.ended_on:
            periods = periods.filter(started_on__lt=self.ended_on)
        if periods.exists():
            raise ValidationError("Этот автомобиль уже закреплён за владельцем в указанный период.")

    def __str__(self):
        return f"{self.car} — {self.owner}"
