from django.db import models

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Topic(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Conference(models.Model):
    title = models.CharField(max_length=200)
    topics = models.ManyToManyField(Topic, related_name="conferences")
    location = models.CharField(max_length=200)
    location_description = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField()
    description = models.TextField()
    participation_conditions = models.TextField()

    class Meta:
        ordering = ["start_date"]

    def check_dates(self):
        if (
            self.start_date
            and self.end_date
            and self.end_date < self.start_date
        ):
            raise ValidationError(
                {"end_date": "Дата окончания не может быть раньше даты начала."}
            )

    def __str__(self):
        return self.title


class PresentationRegistration(models.Model):
    class Result(models.TextChoices):
        PENDING = "pending", "Не рассмотрено"
        RECOMMENDED = "recommended", "Рекомендован к публикации"
        REJECTED = "rejected", "Не рекомендован"

    conference = models.ForeignKey(
        Conference,
        on_delete=models.CASCADE,
        related_name="registrations",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="presentation_registrations",
    )
    presentation_title = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    result = models.CharField(
        max_length=20,
        choices=Result.choices,
        default=Result.PENDING,
    )

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["conference", "author"],
                name="unique_author_conference_registration",
            )
        ]

    def __str__(self):
        return f"{self.author} — {self.conference}"


class Review(models.Model):
    conference = models.ForeignKey(
        Conference,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    text = models.TextField()
    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(10),
        ]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author}: {self.rating}/10"
