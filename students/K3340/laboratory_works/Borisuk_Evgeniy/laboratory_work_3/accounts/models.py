"""Custom user model defined before the initial project migration."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Client or administrator of the billiard club."""

    email = models.EmailField("электронная почта", blank=False)
    tables = models.ManyToManyField(
        "club.Table",
        through="bookings.Booking",
        through_fields=("user", "table"),
        related_name="clients",
        verbose_name="забронированные столы",
    )

    class Meta:
        db_table = "users"
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"
