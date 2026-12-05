from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError


class CarOwner(AbstractUser):
    REQUIRED_FIELDS = ["email", "passport", "home_address", "nationality"]
    birthday = models.DateField("Дата рождения", null=True, blank=True)
    passport = models.CharField("Номер паспорта", max_length=30, unique=True)
    home_address = models.CharField("Домашний адрес", max_length=300)
    nationality = models.CharField("Национальность", max_length=100)

    def __str__(self):
        return self.get_full_name() or self.username


class Car(models.Model):
    registration = models.CharField("Госномер", max_length=15, unique=True)
    brand = models.CharField("Марка", max_length=20)
    model = models.CharField("Модель", max_length=20)
    color = models.CharField("Цвет", max_length=30)
    owners = models.ManyToManyField(CarOwner, through="Ownership", related_name="cars")

    def __str__(self):
        return f"{self.brand} {self.model} {self.registration}"


class Ownership(models.Model):
    owner = models.ForeignKey(
        CarOwner, on_delete=models.CASCADE, related_name="ownerships"
    )
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="ownerships")
    starts_on = models.DateField("Дата начала")
    ends_on = models.DateField("Дата окончания", null=True, blank=True)

    def clean(self):
        if self.ends_on and self.starts_on and self.ends_on <= self.starts_on:
            raise ValidationError("Неположительный период владения")
        if self.car_id and self.starts_on:
            # Полуоткрытые интервалы [start,end) допускают продажу и покупку в один день.
            from django.db.models import Q

            qs = (
                Ownership.objects.filter(car_id=self.car_id)
                .exclude(pk=self.pk)
                .filter(Q(ends_on__isnull=True) | Q(ends_on__gt=self.starts_on))
            )
            if self.ends_on:
                qs = qs.filter(starts_on__lt=self.ends_on)
            if qs.exists():
                raise ValidationError(
                    "Интервалы владения этим автомобилем пересекаются"
                )


class DrivingLicense(models.Model):
    owner = models.OneToOneField(
        CarOwner, on_delete=models.CASCADE, related_name="license"
    )
    number = models.CharField("Номер", max_length=20, unique=True)
    type = models.CharField("Категория", max_length=10)
    issued_on = models.DateField("Дата выдачи")
