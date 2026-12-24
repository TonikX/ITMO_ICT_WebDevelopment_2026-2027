from django.db import models

import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.core.validators import MinValueValidator, MaxValueValidator


def generate_booking_code():
    return f'BR-{uuid.uuid4().hex[:10].upper()}'


class Flight(models.Model):
    class FlightType(models.TextChoices):
        ARRIVAL = 'arrival', 'Прилёт'
        DEPARTURE = 'departure', 'Отлёт'

    flight_number = models.CharField(max_length=10)
    airline = models.CharField(max_length=100)
    departure = models.DateTimeField()
    arrival = models.DateTimeField()
    flight_type = models.CharField(
        max_length=10,
        choices=FlightType.choices
    )
    gate = models.CharField(max_length=10)

    class Meta:
        ordering = ['departure']

    def __str__(self):
        return f'{self.flight_number} — {self.airline}'


class Reservation(models.Model):
    objects = None
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reservations'
    )

    flight = models.ForeignKey(
        Flight,
        on_delete=models.CASCADE,
        related_name='reservations'
    )

    seat_number = models.CharField(max_length=5)

    booking_code = models.CharField(
        max_length=13,
        unique=True,
        default=generate_booking_code,
        editable=False
    )

    ticket_number = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['flight', 'seat_number'],
                name='unique_seat_per_flight'
            )
        ]

    def __str__(self):
        return f'{self.booking_code} — {self.flight}'


class FlightReview(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='flight_reviews'
    )

    flight = models.ForeignKey(
        Flight,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    flight_date = models.DateField()
    text = models.TextField()

    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(10)
        ]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.CheckConstraint(
                condition=Q(rating__gte=1) & Q(rating__lte=10),
                name='rating_between_1_and_10'
            )
        ]

    def __str__(self):
        return f'{self.user} — {self.flight} ({self.rating}/10)'
