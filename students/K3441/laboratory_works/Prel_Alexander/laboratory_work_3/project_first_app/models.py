from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Q, F
from django.utils import timezone


class User(AbstractUser):
    """В практике 2.3 автовладелец становится пользователем системы."""

    birth_date = models.DateField("Дата рождения", null=True, blank=True)
    passport_number = models.CharField("Номер паспорта", max_length=20, blank=True)
    home_address = models.CharField("Домашний адрес", max_length=250, blank=True)
    nationality = models.CharField("Национальность", max_length=80, blank=True)
    is_car_owner = models.BooleanField("Автовладелец", default=False)

    class Meta:
        ordering = ["last_name", "first_name", "pk"]
        verbose_name = "пользователь / автовладелец"
        verbose_name_plural = "пользователи / автовладельцы"

    def __str__(self):
        return self.get_full_name() or self.username

    def clean(self):
        super().clean()
        if self.birth_date and self.birth_date > timezone.localdate():
            raise ValidationError({"birth_date": "Дата рождения не может быть в будущем."})


class Car(models.Model):
    license_plate = models.CharField("Госномер", max_length=15, unique=True)
    brand = models.CharField("Марка", max_length=20)
    model_name = models.CharField("Модель", max_length=20)
    color = models.CharField("Цвет", max_length=30, blank=True)
    owners = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through="Ownership", related_name="cars"
    )

    class Meta:
        ordering = ["brand", "model_name", "pk"]
        verbose_name = "автомобиль"
        verbose_name_plural = "автомобили"

    def __str__(self):
        return "{} {} · {}".format(self.brand, self.model_name, self.license_plate)


class Ownership(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Владелец",
        limit_choices_to={"is_car_owner": True},
        related_name="ownerships",
    )
    car = models.ForeignKey(
        Car, on_delete=models.CASCADE, verbose_name="Автомобиль", related_name="ownerships"
    )
    start_date = models.DateTimeField("Начало владения")
    end_date = models.DateTimeField("Окончание владения", null=True, blank=True)

    class Meta:
        ordering = ["car", "start_date"]
        verbose_name = "владение"
        verbose_name_plural = "владения"
        constraints = [
            models.CheckConstraint(
                check=Q(end_date__isnull=True) | Q(end_date__gt=F("start_date")),
                name="ownership_valid_dates",
            )
        ]

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError({"end_date": "Окончание должно быть позже начала."})
        if self.car_id and self.start_date:
            others = Ownership.objects.filter(car_id=self.car_id).exclude(pk=self.pk)
            if self.end_date:
                others = others.filter(start_date__lt=self.end_date)
            if others.filter(Q(end_date__isnull=True) | Q(end_date__gt=self.start_date)).exists():
                raise ValidationError("Период пересекается с другим владением этим автомобилем.")

    def save(self, *args, **kwargs):
        # Блокируем автомобиль, чтобы две параллельные записи не пересекли периоды.
        with transaction.atomic():
            Car.objects.select_for_update().get(pk=self.car_id)
            self.full_clean()
            super().save(*args, **kwargs)

    def __str__(self):
        return "{} → {}".format(self.owner, self.car)


class DriverLicense(models.Model):
    CATEGORIES = [(value, value) for value in ("A", "B", "C", "D", "BE", "CE", "DE", "M")]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="driver_licenses",
        verbose_name="Владелец",
        limit_choices_to={"is_car_owner": True},
    )
    number = models.CharField("Номер удостоверения", max_length=10, unique=True)
    category = models.CharField("Категория", max_length=10, choices=CATEGORIES)
    issued_at = models.DateTimeField("Дата выдачи")

    class Meta:
        verbose_name = "водительское удостоверение"
        verbose_name_plural = "водительские удостоверения"

    def __str__(self):
        return "{} · {}".format(self.number, self.category)
