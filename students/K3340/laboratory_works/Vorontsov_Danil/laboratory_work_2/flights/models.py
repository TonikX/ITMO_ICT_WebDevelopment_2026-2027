from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Flight(models.Model):
    class Kind(models.TextChoices):
        ARRIVAL = "arrival", "Прилёт"
        DEPARTURE = "departure", "Вылет"

    number = models.CharField("Номер рейса", max_length=12)
    airline = models.CharField("Авиакомпания", max_length=80)
    origin = models.CharField("Откуда", max_length=80)
    destination = models.CharField("Куда", max_length=80)
    departure = models.DateTimeField("Время вылета")
    arrival = models.DateTimeField("Время прилёта")
    kind = models.CharField("Тип", max_length=9, choices=Kind.choices)
    gate = models.CharField("Гейт", max_length=8)
    capacity = models.PositiveSmallIntegerField("Количество мест", validators=[MinValueValidator(1)])
    passengers = models.ManyToManyField(settings.AUTH_USER_MODEL, through="Booking", related_name="flights")

    class Meta:
        ordering = ["departure", "pk"]
        verbose_name = "рейс"
        verbose_name_plural = "рейсы"
        constraints = [
            models.CheckConstraint(check=models.Q(arrival__gt=models.F("departure")), name="flight_arrival_after_departure"),
            models.CheckConstraint(check=models.Q(capacity__gte=1), name="flight_positive_capacity"),
        ]

    def __str__(self):
        return f"{self.number} · {self.origin} — {self.destination}"

    @property
    def flight_date(self):
        moment = self.arrival if self.kind == self.Kind.ARRIVAL else self.departure
        return timezone.localdate(moment)

    def clean(self):
        if self.arrival and self.departure and self.arrival <= self.departure:
            raise ValidationError({"arrival": "Прилёт должен быть позже вылета."})
        if self.pk and self.capacity and self.bookings.filter(seat__gt=self.capacity).exists():
            raise ValidationError({"capacity": "Есть бронирования с номерами выше указанной вместимости."})


class Booking(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name="bookings", verbose_name="Рейс")
    passenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings", verbose_name="Пассажир")
    seat = models.PositiveSmallIntegerField("Место", validators=[MinValueValidator(1)])
    ticket_number = models.CharField("Номер билета", max_length=32, blank=True, null=True, unique=True)

    class Meta:
        ordering = ["seat"]
        verbose_name = "бронирование"
        verbose_name_plural = "бронирования"
        unique_together = [("flight", "seat"), ("flight", "passenger")]
        constraints = [models.CheckConstraint(check=models.Q(seat__gte=1), name="booking_positive_seat")]

    def __str__(self):
        return f"{self.flight.number}, место {self.seat}"

    def clean(self):
        if self.flight_id and self.seat is not None and self.seat > self.flight.capacity:
            raise ValidationError({"seat": f"Выберите место от 1 до {self.flight.capacity}."})


class Review(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name="reviews", verbose_name="Рейс")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Автор")
    flight_date = models.DateField("Дата рейса", editable=False)
    text = models.TextField("Комментарий", max_length=1000)
    rating = models.PositiveSmallIntegerField("Оценка", validators=[MinValueValidator(1), MaxValueValidator(10)])

    class Meta:
        ordering = ["-pk"]
        verbose_name = "отзыв"
        verbose_name_plural = "отзывы"
        constraints = [
            models.CheckConstraint(check=models.Q(rating__gte=1, rating__lte=10), name="review_rating_1_to_10"),
        ]

    def save(self, *args, **kwargs):
        if not self.flight_date:
            self.flight_date = self.flight.flight_date
        super().save(*args, **kwargs)
