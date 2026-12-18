from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

class User(AbstractUser):
    passport_number = models.CharField("Номер паспорта", max_length=20, unique=True)
    home_address = models.CharField("Домашний адрес", max_length=255)
    nationality = models.CharField("Национальность", max_length=100)

    class Meta:
        verbose_name = "Владелец"
        verbose_name_plural = "Владельцы"
        ordering = ["last_name", "first_name", "username"]

    def __str__(self):
        full_name = self.get_full_name()
        return full_name or self.username


class Car(models.Model):
    brand = models.CharField("Марка", max_length=80)
    model_name = models.CharField("Модель", max_length=80)
    year = models.PositiveSmallIntegerField("Год выпуска")
    registration_number = models.CharField("Государственный номер", max_length=20, unique=True)
    vin = models.CharField("VIN", max_length=17, unique=True)
    color = models.CharField("Цвет", max_length=40, blank=True)
    owners = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Ownership",
        related_name="cars",
        verbose_name="Владельцы",
    )
    created_at = models.DateTimeField("Добавлен", auto_now_add=True)

    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"
        ordering = ["brand", "model_name", "year"]

    def __str__(self):
        return f"{self.brand} {self.model_name} ({self.registration_number})"


class Ownership(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ownership_records",
        verbose_name="Владелец",
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name="ownership_records",
        verbose_name="Автомобиль",
    )
    start_date = models.DateField("Дата начала владения")
    end_date = models.DateField("Дата окончания владения", null=True, blank=True)

    class Meta:
        verbose_name = "Период владения"
        verbose_name_plural = "История владения"
        ordering = ["-start_date"]
        constraints = [
            models.CheckConstraint(
                check=Q(end_date__isnull=True) | Q(end_date__gte=models.F("start_date")),
                name="ownership_end_after_start",
            )
        ]

    def clean(self):
        super().clean()
        if self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "Дата окончания не может быть раньше даты начала."})
        if self.car_id and self.start_date:
            overlapping = Ownership.objects.filter(
                car_id=self.car_id,
                start_date__lte=self.end_date or "9999-12-31",
            ).filter(Q(end_date__isnull=True) | Q(end_date__gte=self.start_date))
            if self.pk:
                overlapping = overlapping.exclude(pk=self.pk)
            if overlapping.exists():
                raise ValidationError("Периоды владения одним автомобилем не должны пересекаться.")

    def __str__(self):
        finish = self.end_date or "по настоящее время"
        return f"{self.owner} — {self.car}: {self.start_date} — {finish}"
