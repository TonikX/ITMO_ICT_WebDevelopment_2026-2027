from django.db import models


class Warrior(models.Model):
    class Race(models.TextChoices):
        STUDENT = "s", "student"
        DEVELOPER = "d", "developer"
        TEAMLEAD = "t", "teamlead"

    name = models.CharField(max_length=120)
    race = models.CharField(max_length=1, choices=Race.choices)

    class Meta:
        ordering = ["-id"]
