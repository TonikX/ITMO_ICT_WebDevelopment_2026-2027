from django.db import models


class Warrior(models.Model):
    RACES = [("s", "student"), ("d", "developer"), ("t", "teamlead")]
    name = models.CharField(max_length=120)
    race = models.CharField(max_length=1, choices=RACES)
