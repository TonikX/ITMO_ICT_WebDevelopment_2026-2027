from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Hotel(models.Model):
    name = models.CharField("название", max_length=120)
    owner = models.CharField("владелец", max_length=120)
    address = models.CharField("адрес", max_length=200)
    description = models.TextField("описание")

    def __str__(self):
        return self.name


class Room(models.Model):
    class Type(models.TextChoices):
        STANDARD = "standard", "Стандарт"
        COMFORT = "comfort", "Комфорт"
        SUITE = "suite", "Люкс"

    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="rooms")
    number = models.CharField("номер", max_length=20)
    kind = models.CharField("тип", max_length=16, choices=Type.choices)
    price = models.DecimalField("цена за ночь", max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    capacity = models.PositiveSmallIntegerField("вместимость", validators=[MinValueValidator(1)])
    amenities = models.CharField("удобства", max_length=240)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["hotel", "number"], name="unique_hotel_room")]

    def __str__(self):
        return f"{self.hotel} · {self.number}"


class Reservation(models.Model):
    class Status(models.TextChoices):
        BOOKED = "booked", "Забронировано"
        CHECKED_IN = "checked_in", "Гость заселён"
        CHECKED_OUT = "checked_out", "Гость выехал"

    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="reservations")
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reservations")
    start = models.DateField("заезд")
    end = models.DateField("выезд")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.BOOKED)
    checked_in_at = models.DateTimeField(null=True, blank=True, editable=False)
    checked_out_at = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ["-start", "-pk"]
        constraints = [models.CheckConstraint(condition=models.Q(end__gt=models.F("start")), name="hotel_valid_stay_dates")]

    def __str__(self):
        return f"{self.guest} · {self.room} · {self.start}"


class Review(models.Model):
    reservation = models.OneToOneField(Reservation, on_delete=models.CASCADE, related_name="review")
    text = models.TextField("отзыв", max_length=2000)
    rating = models.PositiveSmallIntegerField("оценка", validators=[MinValueValidator(1), MaxValueValidator(10)])
    created_at = models.DateTimeField(auto_now_add=True)
