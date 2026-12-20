from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q


class Owner(AbstractUser):
    first_name = models.CharField("Имя", max_length=30)
    last_name = models.CharField("Фамилия", max_length=30)
    birth_date = models.DateField("Дата рождения", blank=True, null=True)
    passport_number = models.CharField("Номер паспорта", max_length=30, blank=True)
    home_address = models.CharField("Домашний адрес", max_length=200, blank=True)
    nationality = models.CharField("Национальность", max_length=80, blank=True)
    cars = models.ManyToManyField("Car", through="Ownership", related_name="owners")

    REQUIRED_FIELDS = ["first_name", "last_name"]


class Car(models.Model):
    registration_number = models.CharField("Госномер", max_length=15, unique=True)
    make = models.CharField("Марка", max_length=20)
    model = models.CharField("Модель", max_length=20)
    color = models.CharField("Цвет", max_length=30, blank=True)

    def __str__(self):
        return f"{self.make} {self.model} ({self.registration_number})"


class Ownership(models.Model):
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="ownerships")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="ownerships")
    start_date = models.DateField("Дата начала")
    end_date = models.DateField("Дата окончания", blank=True, null=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__isnull=True) | Q(end_date__gt=F("start_date")),
                name="ownership_end_after_start",
            ),
            models.UniqueConstraint(
                fields=["car", "start_date"], name="unique_car_ownership_start"
            ),
        ]

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError({"end_date": "Дата окончания должна быть позже начала."})
        if not self.car_id or not self.start_date:
            return
        periods = Ownership.objects.filter(car_id=self.car_id).exclude(pk=self.pk)
        periods = periods.filter(Q(end_date__isnull=True) | Q(end_date__gt=self.start_date))
        if self.end_date:
            periods = periods.filter(start_date__lt=self.end_date)
        if periods.exists():
            raise ValidationError("Период пересекается с другим владением этим автомобилем.")

    def __str__(self):
        return f"{self.owner.username} — {self.car.registration_number}, {self.start_date}"


class DriverLicense(models.Model):
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="licenses")
    number = models.CharField("Номер удостоверения", max_length=10, unique=True)
    license_type = models.CharField(
        "Тип", max_length=10, choices=[("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")]
    )
    issued_on = models.DateField("Дата выдачи")

    def __str__(self):
        return self.number
