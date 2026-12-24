from django.db import models
from django.contrib.auth.models import AbstractUser


class Club(models.Model):
    name = models.CharField(max_length=120, unique=True)
    country = models.CharField(max_length=80)
    city = models.CharField(max_length=80)
    contact_person = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)

    def __str__(self):
        return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        ALPINIST = "alpinist", "Альпинист"
        EMPLOYEE = "employee", "Сотрудник"

    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    address = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=30, blank=True, null=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.ALPINIST)

    club = models.ForeignKey(Club, on_delete=models.SET_NULL, null=True, blank=True, related_name="users")

    def __str__(self):
        return f"{self.role}: {self.full_name} - {self.email}"


class Mountain(models.Model):
    name = models.CharField(max_length=20, unique=True)
    height = models.IntegerField()
    country = models.CharField(max_length=80)
    region = models.CharField(max_length=120)

    def __str__(self):
        return f"{self.name}, {self.height}"


class AscentStatus(models.Model):
    name = models.CharField(max_length=120, unique=True)

    def __str__(self):
        return self.name


class Ascent(models.Model):
    mountain = models.ForeignKey(Mountain, on_delete=models.CASCADE, related_name="ascents")
    status = models.ForeignKey(AscentStatus, on_delete=models.PROTECT, related_name="ascents")
    route_description = models.TextField()
    duration_hours = models.IntegerField()
    planned_start = models.DateTimeField()
    planned_end = models.DateTimeField()
    actual_start = models.DateTimeField(blank=True, null=True)
    actual_end = models.DateTimeField(blank=True, null=True)
    group_success = models.BooleanField(blank=True, null=True, default=False)
    group_notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Восхождение на {self.mountain.name}"


class Incident(models.Model):
    name = models.CharField(max_length=150, unique=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class AscentParticipant(models.Model):
    ascent = models.ForeignKey(Ascent, on_delete=models.CASCADE, related_name="participants")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ascents")

    success = models.BooleanField(blank=True, null=True, default=False)

    incident = models.ForeignKey(Incident, on_delete=models.SET_NULL, null=True, blank=True, related_name="participants")
    notes = models.TextField(null=True, blank=True)

    is_leader = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user} участвует в {self.ascent}"

    class Meta:
        unique_together = ("ascent", "user")
