from django.db import models
from django.core.validators import MinValueValidator


class Club(models.Model):
    name = models.CharField(max_length=150)
    country = models.CharField(max_length=80)
    city = models.CharField(max_length=100)
    contact = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)


class Climber(models.Model):
    name = models.CharField(max_length=180)
    address = models.CharField(max_length=250)
    club = models.ForeignKey(Club, related_name="climbers", on_delete=models.PROTECT)


class Mountain(models.Model):
    name = models.CharField(max_length=150)
    height = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    country = models.CharField(max_length=80)
    region = models.CharField(max_length=120)


class Ascent(models.Model):
    group_name = models.CharField(max_length=150)
    organizer = models.ForeignKey(Club, related_name="ascents", on_delete=models.PROTECT)
    mountain = models.ForeignKey(Mountain, related_name="ascents", on_delete=models.PROTECT)
    route = models.TextField()
    planned_duration = models.DurationField()
    planned_start = models.DateTimeField()
    planned_end = models.DateTimeField()
    actual_start = models.DateTimeField(null=True, blank=True)
    actual_end = models.DateTimeField(null=True, blank=True)
    success = models.BooleanField(null=True, blank=True)
    details = models.TextField(blank=True)
    members = models.ManyToManyField(Climber, through="Participation", related_name="ascents")


class Participation(models.Model):
    ascent = models.ForeignKey(Ascent, related_name="entries", on_delete=models.CASCADE)
    climber = models.ForeignKey(Climber, related_name="entries", on_delete=models.PROTECT)
    success = models.BooleanField(null=True, blank=True)
    incident = models.CharField(max_length=120, blank=True)
    details = models.TextField(blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["ascent", "climber"], name="unique_group_member")]
