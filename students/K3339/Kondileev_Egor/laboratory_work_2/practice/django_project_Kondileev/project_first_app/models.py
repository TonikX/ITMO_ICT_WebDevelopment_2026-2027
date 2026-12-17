from django.db import models
from django.contrib.auth.models import AbstractUser


# ==========================================
# ПОЛЬЗОВАТЕЛЬ — АВТОВЛАДЕЛЕЦ
# ==========================================

class User(AbstractUser):

    name = models.CharField(
        max_length=30,
        blank=True,
        null=True,
        verbose_name='Имя'
    )

    surname = models.CharField(
        max_length=30,
        blank=True,
        null=True,
        verbose_name='Фамилия'
    )

    passport_number = models.CharField(
        max_length=20,
        verbose_name='Номер паспорта'
    )

    home_address = models.CharField(
        max_length=255,
        verbose_name='Домашний адрес'
    )

    nationality = models.CharField(
        max_length=100,
        verbose_name='Национальность'
    )

    def __str__(self):
        return f'{self.surname} {self.name} ({self.username})'

    class Meta:
        verbose_name = 'Автовладелец'
        verbose_name_plural = 'Автовладельцы'


# ==========================================
# АВТОМОБИЛЬ
# ==========================================

class Car(models.Model):

    id_car = models.AutoField(primary_key=True)

    registration_number = models.CharField(
        max_length=15
    )

    brand = models.CharField(
        max_length=20
    )

    model = models.CharField(
        max_length=20
    )

    color = models.CharField(
        max_length=30,
        null=True,
        blank=True
    )

    def __str__(self):
        return f'{self.brand} {self.model} ({self.registration_number})'

    class Meta:
        verbose_name = 'Автомобиль'
        verbose_name_plural = 'Автомобили'


# ==========================================
# ВЛАДЕНИЕ АВТОМОБИЛЕМ
# ==========================================

class Ownership(models.Model):

    id_owner_car = models.AutoField(primary_key=True)

    owner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ownerships',
        db_column='id_owner'
    )

    car = models.ForeignKey(
        Car,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ownerships',
        db_column='id_car'
    )

    start_date = models.DateTimeField()

    end_date = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f'{self.owner} — {self.car}'

    class Meta:
        verbose_name = 'Владение'
        verbose_name_plural = 'Владения'


# ==========================================
# ВОДИТЕЛЬСКОЕ УДОСТОВЕРЕНИЕ
# ==========================================

class DrivingLicense(models.Model):

    id_license = models.AutoField(primary_key=True)

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='driving_licenses',
        db_column='id_owner'
    )

    license_number = models.CharField(
        max_length=10
    )

    license_type = models.CharField(
        max_length=10
    )

    issue_date = models.DateTimeField()

    def __str__(self):
        return f'{self.license_number} — {self.owner}'

    class Meta:
        verbose_name = 'Водительское удостоверение'
        verbose_name_plural = 'Водительские удостоверения'
