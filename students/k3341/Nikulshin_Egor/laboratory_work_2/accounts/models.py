from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    passport_number = models.CharField(
        max_length=20,
        unique=True,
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

    REQUIRED_FIELDS = [
    'email',
    'passport_number',
    'home_address',
    'nationality',
    ]

    def __str__(self):
        return self.username

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
