from datetime import date
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Company(models.Model):
    name = models.CharField("Название", max_length=200)
    legal_address = models.CharField("Юридический адрес", max_length=300)
    egrul_code = models.CharField("Код ЕГРЮЛ", max_length=13, unique=True)

    def __str__(self):
        return self.name


class Decorator(models.Model):
    name = models.CharField("ФИО", max_length=200)
    phone = models.CharField("Телефон", max_length=40)
    address = models.CharField("Адрес", max_length=300)
    education = models.CharField("Образование", max_length=150)
    institution = models.CharField("Учебное заведение", max_length=200)
    category = models.CharField(
        "Категория",
        max_length=10,
        choices=[
            ("highest", "Высшая"),
            ("first", "Первая"),
            ("none", "Без категории"),
        ],
    )

    def __str__(self):
        return self.name


class Site(models.Model):
    name = models.CharField("Название", max_length=200)
    address = models.CharField("Адрес", max_length=300)
    is_serviced = models.BooleanField("Обслуживается", default=True)
    contract_details = models.TextField("Реквизиты договора", blank=True)
    decorators = models.ManyToManyField(Decorator, blank=True, related_name="sites")

    def clean(self):
        if self.is_serviced and not self.contract_details.strip():
            raise ValidationError({"contract_details": "Укажите реквизиты договора"})

    def __str__(self):
        return self.name


class Zone(models.Model):
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name="zones")
    name = models.CharField("Название", max_length=150)

    class Meta:
        unique_together = ["site", "name"]

    def __str__(self):
        return f"{self.site}: {self.name}"


class Species(models.Model):
    name = models.CharField("Вид растения", max_length=150, unique=True)
    life_form = models.CharField("Жизненная форма", max_length=100)
    planting_period = models.CharField("Время высадки", max_length=200)
    flowering_period = models.CharField("Время цветения", max_length=200)
    characteristics = models.TextField("Особенности", blank=True)

    def __str__(self):
        return self.name


class Plant(models.Model):
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name="plants")
    local_number = models.PositiveIntegerField(
        "Номер в зоне", validators=[MinValueValidator(1)]
    )
    species = models.ForeignKey(
        Species, on_delete=models.CASCADE, related_name="plants"
    )
    planted_on = models.DateField("Дата высадки")
    age_at_planting = models.PositiveIntegerField("Возраст при высадке, лет", default=0)

    class Meta:
        unique_together = ["zone", "local_number"]

    @property
    def age(self):
        today = date.today()
        years = today.year - self.planted_on.year
        if (today.month, today.day) < (self.planted_on.month, self.planted_on.day):
            years -= 1
        return self.age_at_planting + years

    def clean(self):
        if self.planted_on and self.planted_on > date.today():
            raise ValidationError("Дата высадки ещё не наступила")

    def __str__(self):
        return f"{self.species}, №{self.local_number}, {self.zone}"


class Employee(models.Model):
    name = models.CharField("ФИО", max_length=200)
    phone = models.CharField("Телефон", max_length=40)
    address = models.CharField("Адрес", max_length=300)

    def __str__(self):
        return self.name


class CareAssignment(models.Model):
    plant = models.ForeignKey(
        Plant, on_delete=models.CASCADE, related_name="care_assignments"
    )
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="care_assignments"
    )
    date = models.DateField("Дата ухода")

    class Meta:
        unique_together = ["plant", "date"]

    def __str__(self):
        return f"{self.employee}, {self.date}, {self.plant}"


class WateringRule(models.Model):
    species = models.ForeignKey(
        Species, on_delete=models.CASCADE, related_name="watering_rules"
    )
    min_age = models.PositiveIntegerField("Возраст от", default=0)
    max_age = models.PositiveIntegerField("Возраст до")
    season = models.CharField(
        "Сезон",
        max_length=10,
        choices=[
            ("winter", "Зима"),
            ("spring", "Весна"),
            ("summer", "Лето"),
            ("autumn", "Осень"),
        ],
    )
    every_days = models.PositiveIntegerField(
        "Раз в N дней", validators=[MinValueValidator(1)]
    )
    time = models.TimeField("Время полива")
    liters = models.DecimalField(
        "Норма воды, л",
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    def clean(self):
        if (
            self.min_age is not None
            and self.max_age is not None
            and self.min_age > self.max_age
        ):
            raise ValidationError("Неправильный диапазон возраста")

    def __str__(self):
        return f"{self.species}, {self.get_season_display()}"
