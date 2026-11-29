from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField(
        unique=True,
        verbose_name="Электронная почта",
    )
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Номер телефона",
    )

    REQUIRED_FIELDS = ["email"]

    def __str__(self):
        return self.get_full_name() or self.username