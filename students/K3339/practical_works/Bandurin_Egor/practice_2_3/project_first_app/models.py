from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import F, Q
from django.urls import reverse


class Owner(AbstractUser):
    last_name = models.CharField("Фамилия", max_length=30)
    first_name = models.CharField("Имя", max_length=30)
    birth_date = models.DateField("Дата рождения", null=True, blank=True)
    passport_number = models.CharField(
        "Номер паспорта", max_length=10, unique=True, null=True, blank=True,
        validators=[RegexValidator(r"^[0-9]{10}$", "Введите серию и номер паспорта: 10 цифр без пробелов.")],
    )
    home_address = models.CharField("Домашний адрес", max_length=255, blank=True)
    nationality = models.CharField("Национальность", max_length=50, blank=True)
    cars = models.ManyToManyField("Car", through="Ownership", related_name="owners")

    class Meta:
        ordering = ["last_name", "first_name", "pk"]
        verbose_name = "Владелец"
        verbose_name_plural = "Владельцы"

    def __str__(self):
        return self.get_full_name() or self.username

    def get_full_name(self):
        return f"{self.last_name} {self.first_name}".strip()

    def get_absolute_url(self):
        return reverse("owner_detail", args=[self.pk])


class Car(models.Model):
    registration_number = models.CharField("Госномер", max_length=15, unique=True)
    brand = models.CharField("Марка", max_length=20)
    model = models.CharField("Модель", max_length=20)
    color = models.CharField("Цвет", max_length=30, blank=True)

    class Meta:
        ordering = ["brand", "model", "registration_number"]
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"

    def __str__(self):
        return f"{self.brand} {self.model} ({self.registration_number})"

    def get_absolute_url(self):
        return reverse("car_detail", args=[self.pk])


class Ownership(models.Model):
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="ownerships", verbose_name="Владелец")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="ownerships", verbose_name="Автомобиль")
    start_date = models.DateField("Дата начала владения")
    end_date = models.DateField("Дата окончания владения", null=True, blank=True)

    class Meta:
        ordering = ["-start_date", "pk"]
        verbose_name = "Период владения"
        verbose_name_plural = "Периоды владения"
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__isnull=True) | Q(end_date__gte=F("start_date")),
                name="ownership_dates_in_order",
            ),
        ]

    def __str__(self):
        return f"{self.owner}: {self.car} с {self.start_date}"

    def clean(self):
        super().clean()
        if self.end_date and self.start_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "Дата окончания не может быть раньше даты начала."})
        if not self.car_id or not self.start_date:
            return
        overlaps = Ownership.objects.filter(car_id=self.car_id).exclude(pk=self.pk)
        overlaps = overlaps.filter(Q(end_date__isnull=True) | Q(end_date__gte=self.start_date))
        if self.end_date:
            overlaps = overlaps.filter(start_date__lte=self.end_date)
        if overlaps.exists():
            raise ValidationError("У автомобиля уже есть владелец в указанный период. Проверьте даты владения.")


class DriverLicense(models.Model):
    class Category(models.TextChoices):
        A = "A", "A"
        A1 = "A1", "A1"
        B = "B", "B"
        B1 = "B1", "B1"
        C = "C", "C"
        C1 = "C1", "C1"
        D = "D", "D"
        D1 = "D1", "D1"
        BE = "BE", "BE"
        CE = "CE", "CE"
        DE = "DE", "DE"
        C1E = "C1E", "C1E"
        D1E = "D1E", "D1E"
        M = "M", "M"
        TM = "Tm", "Tm"
        TB = "Tb", "Tb"

    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="licenses", verbose_name="Владелец")
    number = models.CharField("Номер удостоверения", max_length=10, unique=True)
    category = models.CharField("Категория", max_length=10, choices=Category.choices)
    issue_date = models.DateField("Дата выдачи")

    class Meta:
        ordering = ["-issue_date", "pk"]
        verbose_name = "Водительское удостоверение"
        verbose_name_plural = "Водительские удостоверения"

    def __str__(self):
        return f"{self.number}, категория {self.category}"
