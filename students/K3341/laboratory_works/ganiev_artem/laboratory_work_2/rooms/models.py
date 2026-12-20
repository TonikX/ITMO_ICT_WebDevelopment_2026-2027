from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Building(models.Model):
    name = models.CharField("название", max_length=100, unique=True)
    address = models.CharField("адрес", max_length=140)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Feature(models.Model):
    name = models.CharField("название", max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Room(models.Model):
    building = models.ForeignKey(
        Building, verbose_name="корпус", related_name="rooms", on_delete=models.PROTECT
    )
    code = models.CharField("номер", max_length=16)
    name = models.CharField("название", max_length=100)
    capacity = models.PositiveSmallIntegerField(
        "места", validators=[MinValueValidator(1), MaxValueValidator(500)]
    )
    features = models.ManyToManyField(Feature, verbose_name="оснащение", related_name="rooms", blank=True)
    description = models.TextField("описание", max_length=1000, blank=True)

    class Meta:
        ordering = ["building__name", "code", "id"]
        constraints = [
            models.UniqueConstraint(fields=["building", "code"], name="room_code_in_building"),
            models.CheckConstraint(condition=Q(capacity__range=(1, 500)), name="room_valid_capacity"),
        ]

    def __str__(self):
        return f"{self.building} · {self.code} {self.name}"


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "На рассмотрении"
        APPROVED = "approved", "Подтверждена"
        REJECTED = "rejected", "Отклонена"

    room = models.ForeignKey(Room, verbose_name="аудитория", related_name="bookings", on_delete=models.PROTECT)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="bookings", on_delete=models.CASCADE)
    day = models.DateField("дата", db_index=True)
    slot = models.PositiveSmallIntegerField(
        "время", choices=[(hour, f"{hour:02}:00–{hour + 1:02}:00") for hour in range(8, 20)]
    )
    purpose = models.CharField("цель", max_length=200)
    status = models.CharField(max_length=8, choices=Status, default=Status.PENDING, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-day", "slot", "id"]
        constraints = [
            models.CheckConstraint(condition=Q(slot__range=(8, 19)), name="booking_valid_slot"),
            models.CheckConstraint(
                condition=Q(status__in=["pending", "approved", "rejected"]), name="booking_valid_status"
            ),
            models.UniqueConstraint(
                fields=["room", "day", "slot"],
                condition=Q(status__in=["pending", "approved"]),
                name="booking_one_active_per_slot",
            ),
        ]

    @staticmethod
    def validate_day(day):
        if day < timezone.localdate():
            raise ValidationError("Укажите сегодняшнюю или будущую дату.")

    def __str__(self):
        return f"{self.room.code} · {self.day:%d.%m.%Y} · {self.get_slot_display()}"
