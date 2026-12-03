from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class CarOwner(AbstractUser):
    """Автовладелец (расширенная модель пользователя из ПР 2.3)."""

    birth_date = models.DateField(null=True, blank=True, verbose_name="Дата рождения")
    passport_number = models.CharField(
        max_length=20, blank=True, verbose_name="Номер паспорта"
    )
    home_address = models.CharField(
        max_length=255, blank=True, verbose_name="Домашний адрес"
    )
    nationality = models.CharField(
        max_length=100, blank=True, verbose_name="Национальность"
    )
    cars = models.ManyToManyField(
        "Car",
        through="Ownership",
        related_name="owners",
        verbose_name="Автомобили",
    )

    class Meta:
        verbose_name = "Автовладелец"
        verbose_name_plural = "Автовладельцы"

    def __str__(self):
        full_name = f"{self.last_name} {self.first_name}".strip()
        return full_name or self.username


class DriverLicense(models.Model):
    """Водительское удостоверение автовладельца."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="licenses",
        verbose_name="Владелец",
    )
    license_number = models.CharField(
        max_length=20, unique=True, verbose_name="Номер удостоверения"
    )
    license_type = models.CharField(max_length=10, verbose_name="Категория")
    issue_date = models.DateField(verbose_name="Дата выдачи")

    class Meta:
        verbose_name = "Водительское удостоверение"
        verbose_name_plural = "Водительские удостоверения"

    def __str__(self):
        return f"{self.license_number} ({self.license_type}) — {self.owner}"


class Car(models.Model):
    """Автомобиль."""

    state_number = models.CharField(
        max_length=15, unique=True, verbose_name="Государственный номер"
    )
    brand = models.CharField(max_length=50, verbose_name="Марка")
    model = models.CharField(max_length=50, verbose_name="Модель")
    color = models.CharField(max_length=30, verbose_name="Цвет")

    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"

    def __str__(self):
        return f"{self.brand} {self.model} ({self.state_number}, {self.color})"


class Ownership(models.Model):
    """Ассоциативная сущность владения автомобилем (M2M through)."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ownerships",
        verbose_name="Владелец",
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name="ownerships",
        verbose_name="Автомобиль",
    )
    start_date = models.DateField(verbose_name="Дата начала владения")
    end_date = models.DateField(
        null=True, blank=True, verbose_name="Дата окончания владения"
    )

    class Meta:
        verbose_name = "Владение"
        verbose_name_plural = "Владения"

    def __str__(self):
        return f"{self.owner} -> {self.car} (с {self.start_date})"
