from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.db.models import F, Q


SEAT_COUNT = 60


class FlightStatus(models.TextChoices):
    SCHEDULED = "scheduled", "Запланирован"
    DELAYED = "delayed", "Задержан"
    DEPARTED = "departed", "Вылетел"
    ARRIVED = "arrived", "Прибыл"
    CANCELLED = "cancelled", "Отменён"


class ReservationStatus(models.TextChoices):
    BOOKED = "booked", "Создана"
    CHECKED_IN = "checked_in", "Зарегистрирована"
    CANCELLED = "cancelled", "Отменена"


ACTIVE_RESERVATIONS = (ReservationStatus.BOOKED, ReservationStatus.CHECKED_IN)


class User(AbstractUser):
    phone_number = models.CharField(max_length=32, blank=True)


class Airport(models.Model):
    iata_code = models.CharField(
        max_length=3,
        unique=True,
        validators=[RegexValidator(r"^[A-Z]{3}$", "Введите три латинские буквы в верхнем регистре.")],
    )
    name = models.CharField(max_length=120)
    city = models.CharField(max_length=120)

    def __str__(self):
        return f"{self.iata_code} ({self.city})"


class Airline(models.Model):
    code = models.CharField(max_length=12, unique=True)
    name = models.CharField(max_length=120)

    def __str__(self):
        return self.name


class Flight(models.Model):
    number = models.CharField(max_length=12)
    airline = models.ForeignKey(Airline, on_delete=models.PROTECT, related_name="flights")
    origin = models.ForeignKey(Airport, on_delete=models.PROTECT, related_name="departures")
    destination = models.ForeignKey(Airport, on_delete=models.PROTECT, related_name="arrivals")
    departure_at = models.DateTimeField()
    arrival_at = models.DateTimeField()
    departure_gate = models.CharField(max_length=12, blank=True)
    status = models.CharField(max_length=12, choices=FlightStatus.choices, default=FlightStatus.SCHEDULED)
    passengers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Reservation",
        related_name="booked_flights",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["number", "departure_at"], name="unique_flight_departure"),
            models.CheckConstraint(check=~Q(origin=F("destination")), name="different_flight_airports"),
            models.CheckConstraint(
                check=Q(arrival_at__gt=F("departure_at")),
                name="flight_arrival_after_departure",
            ),
            models.CheckConstraint(check=Q(status__in=FlightStatus.values), name="valid_flight_status"),
        ]

    def __str__(self):
        return self.number


class Reservation(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.PROTECT, related_name="reservations")
    passenger = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reservations",
    )
    seat_number = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(SEAT_COUNT)]
    )
    status = models.CharField(
        max_length=12,
        choices=ReservationStatus.choices,
        default=ReservationStatus.BOOKED,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    ticket_number = models.CharField(max_length=32, unique=True, null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["flight", "seat_number"],
                condition=Q(status__in=ACTIVE_RESERVATIONS),
                name="unique_active_seat",
            ),
            models.UniqueConstraint(
                fields=["flight", "passenger"],
                condition=Q(status__in=ACTIVE_RESERVATIONS),
                name="unique_active_passenger",
            ),
            models.CheckConstraint(
                check=Q(seat_number__gte=1, seat_number__lte=SEAT_COUNT),
                name="seat_within_flight_layout",
            ),
            models.CheckConstraint(
                check=(
                    Q(
                        status=ReservationStatus.BOOKED,
                        checked_in_at__isnull=True,
                        cancelled_at__isnull=True,
                        ticket_number__isnull=True,
                    )
                    | (
                        Q(
                            status=ReservationStatus.CHECKED_IN,
                            checked_in_at__isnull=False,
                            checked_in_at__gte=F("created_at"),
                            cancelled_at__isnull=True,
                            ticket_number__isnull=False,
                        )
                        & ~Q(ticket_number="")
                    )
                    | Q(
                        status=ReservationStatus.CANCELLED,
                        checked_in_at__isnull=True,
                        cancelled_at__isnull=False,
                        cancelled_at__gte=F("created_at"),
                        ticket_number__isnull=True,
                    )
                ),
                name="valid_reservation_status_data",
            ),
        ]


class Review(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.PROTECT, related_name="reviews")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="flight_reviews",
    )
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["flight", "author"], name="unique_flight_review_author"),
            models.CheckConstraint(check=Q(rating__gte=1, rating__lte=10), name="review_rating_range"),
        ]
