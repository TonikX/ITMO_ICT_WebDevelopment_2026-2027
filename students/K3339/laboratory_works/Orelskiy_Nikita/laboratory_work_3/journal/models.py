from datetime import timedelta

from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class Club(models.Model):
    name = models.CharField(max_length=150)
    country = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)


class Section(models.Model):
    club = models.ForeignKey(Club, on_delete=models.PROTECT, related_name="sections")
    name = models.CharField(max_length=120)

    class Meta:
        unique_together = [("club", "name")]


class Climber(models.Model):
    club = models.ForeignKey(Club, on_delete=models.PROTECT, related_name="climbers")
    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.SET_NULL)
    full_name = models.CharField(max_length=150)
    address = models.TextField()
    phone = models.CharField(max_length=30)


class Mountain(models.Model):
    name = models.CharField(max_length=120)
    height_m = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    country = models.CharField(max_length=100)
    region = models.CharField(max_length=100)


class Ascent(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "Запланировано"
        ACTIVE = "active", "В процессе"
        COMPLETED = "completed", "Завершено"
        CANCELLED = "cancelled", "Отменено"

    section = models.ForeignKey(Section, on_delete=models.PROTECT, related_name="ascents")
    mountain = models.ForeignKey(Mountain, on_delete=models.PROTECT, related_name="ascents")
    route_description = models.TextField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PLANNED)
    planned_start = models.DateTimeField()
    planned_end = models.DateTimeField()
    actual_start = models.DateTimeField(null=True)
    actual_end = models.DateTimeField(null=True)
    group_success = models.BooleanField(null=True)
    group_note = models.TextField(null=True, blank=True)
    climbers = models.ManyToManyField(Climber, through="Participation", related_name="ascents")

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=Q(planned_end__gt=F("planned_start")), name="plan_order"
            ),
            models.CheckConstraint(
                check=Q(actual_end__gt=F("actual_start")), name="actual_order"
            ),
        ]

    @property
    def planned_minutes(self) -> int:
        return (self.planned_end - self.planned_start) // timedelta(minutes=1)

    @property
    def actual_minutes(self) -> int | None:
        if self.actual_end:
            return (self.actual_end - self.actual_start) // timedelta(minutes=1)
        return None


class Participation(models.Model):
    ascent = models.ForeignKey(Ascent, on_delete=models.CASCADE, related_name="participants")
    climber = models.ForeignKey(
        Climber, on_delete=models.PROTECT, related_name="participations"
    )
    is_leader = models.BooleanField(default=False)
    individual_success = models.BooleanField(null=True)
    incident_type = models.CharField(max_length=20, null=True, blank=True)
    incident_description = models.TextField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["ascent", "climber"], name="one_seat"),
            models.UniqueConstraint(
                fields=["ascent"], condition=Q(is_leader=True), name="one_leader"
            ),
        ]
