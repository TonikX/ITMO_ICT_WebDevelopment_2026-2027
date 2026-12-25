from django.db import models


# Поля Warrior из примера курса, участвующие в двух учебных запросах.
class Warrior(models.Model):
    race_types = (
        ('s', 'student'),
        ('d', 'developer'),
        ('t', 'teamlead'),
    )
    race = models.CharField(max_length=1, choices=race_types)
    name = models.CharField(max_length=120)
    level = models.IntegerField(default=0)

    def __str__(self):
        return self.name
