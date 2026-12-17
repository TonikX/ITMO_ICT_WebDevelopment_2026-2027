from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q

SEAT_COUNT = 60


class Flight(models.Model):
    class Direction(models.TextChoices):
        DEPARTURE = "departure", "Вылет"
        ARRIVAL = "arrival", "Прилёт"

    number = models.CharField("номер рейса", max_length=12)
    airline = models.CharField("авиакомпания", max_length=100)
    origin = models.CharField("аэропорт вылета", max_length=100)
    destination = models.CharField("аэропорт прилёта", max_length=100)
    departure_at = models.DateTimeField("вылет")
    arrival_at = models.DateTimeField("прилёт")
    direction = models.CharField("тип", max_length=10, choices=Direction.choices)
    gate = models.CharField("выход", max_length=12)

    class Meta:
        verbose_name = "рейс"
        verbose_name_plural = "рейсы"
        constraints = [
            models.UniqueConstraint(fields=["number", "departure_at"], name="unique_flight_departure"),
            models.CheckConstraint(check=Q(arrival_at__gt=F("departure_at")), name="arrival_after_departure"),
        ]

    def clean(self):
        if self.departure_at and self.arrival_at and self.arrival_at <= self.departure_at:
            raise ValidationError({"arrival_at": "Прилёт должен быть позже вылета."})
        if self.departure_at and Flight.objects.exclude(pk=self.pk).filter(
            number=self.number, departure_at=self.departure_at
        ).exists():
            raise ValidationError({"number": "Рейс с этим номером и временем вылета уже есть."})

    @property
    def board_time(self):
        return self.arrival_at if self.direction == self.Direction.ARRIVAL else self.departure_at

    def __str__(self):
        return f"{self.number} · {self.origin} → {self.destination}"


class Reservation(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name="reservations", verbose_name="рейс")
    passenger = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reservations", verbose_name="пассажир"
    )
    seat = models.PositiveSmallIntegerField(
        "место", validators=[MinValueValidator(1), MaxValueValidator(SEAT_COUNT)]
    )
    ticket_number = models.CharField("номер билета", max_length=32, blank=True, null=True, unique=True)
    checked_in = models.BooleanField("зарегистрирован на рейс", default=False)

    class Meta:
        verbose_name = "бронь"
        verbose_name_plural = "брони"
        constraints = [
            models.UniqueConstraint(fields=["flight", "seat"], name="unique_flight_seat"),
            models.UniqueConstraint(fields=["flight", "passenger"], name="unique_flight_passenger"),
            models.CheckConstraint(check=Q(seat__gte=1, seat__lte=SEAT_COUNT), name="seat_within_layout"),
            models.CheckConstraint(
                check=Q(checked_in=False) | (Q(ticket_number__isnull=False) & ~Q(ticket_number="")),
                name="ticket_for_checked_in_passenger",
            ),
        ]

    def __str__(self):
        return f"{self.flight.number} · место {self.seat}"


class Review(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name="reviews", verbose_name="рейс")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="flight_reviews", verbose_name="автор"
    )
    flight_date = models.DateField("дата рейса")
    text = models.TextField("отзыв", max_length=2000)
    rating = models.PositiveSmallIntegerField(
        "оценка", validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    created_at = models.DateTimeField("дата отзыва", auto_now_add=True)

    class Meta:
        verbose_name = "отзыв"
        verbose_name_plural = "отзывы"
        ordering = ["-created_at", "-pk"]
        constraints = [
            models.CheckConstraint(check=Q(rating__gte=1, rating__lte=10), name="review_rating_between_1_and_10"),
        ]

    def __str__(self):
        return f"{self.flight.number} · {self.rating}/10"
