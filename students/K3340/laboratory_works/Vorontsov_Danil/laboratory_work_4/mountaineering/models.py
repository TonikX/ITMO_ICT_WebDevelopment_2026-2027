from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class Club(models.Model):
    name = models.CharField(max_length=150)
    country = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    contact_name = models.CharField(max_length=150)
    email = models.EmailField(max_length=254)
    phone = models.CharField(max_length=30)

    class Meta:
        db_table = "club"
        ordering = ["name", "pk"]

    def __str__(self):
        return self.name


class Climber(models.Model):
    club = models.ForeignKey(Club, on_delete=models.PROTECT, related_name="climbers")
    full_name = models.CharField(max_length=150)
    address = models.CharField(max_length=250)

    class Meta:
        db_table = "climber"
        ordering = ["full_name", "pk"]

    def __str__(self):
        return self.full_name


class Mountain(models.Model):
    name = models.CharField(max_length=150)
    height_m = models.IntegerField(validators=[MinValueValidator(1)])
    country = models.CharField(max_length=100)
    region = models.CharField(max_length=150)

    class Meta:
        db_table = "mountain"
        ordering = ["name", "pk"]
        constraints = [
            models.CheckConstraint(condition=Q(height_m__gt=0), name="mountain_positive_height"),
        ]

    def __str__(self):
        return self.name


class Ascent(models.Model):
    organizer_club = models.ForeignKey(Club, on_delete=models.PROTECT, related_name="organized_ascents")
    mountain = models.ForeignKey(Mountain, on_delete=models.PROTECT, related_name="ascents")
    route_description = models.TextField()
    planned_start_at = models.DateTimeField()
    planned_end_at = models.DateTimeField()
    actual_start_at = models.DateTimeField(null=True, blank=True)
    actual_end_at = models.DateTimeField(null=True, blank=True)
    group_success = models.BooleanField(null=True, blank=True)
    group_notes = models.TextField(blank=True, default="")
    climbers = models.ManyToManyField(Climber, through="Participation", related_name="ascents")

    class Meta:
        db_table = "ascent"
        ordering = ["planned_start_at", "pk"]
        constraints = [
            models.CheckConstraint(
                condition=Q(planned_end_at__gte=F("planned_start_at")),
                name="ascent_planned_dates_in_order",
            ),
            models.CheckConstraint(
                condition=Q(actual_end_at__isnull=True)
                | Q(actual_start_at__isnull=False, actual_end_at__gte=F("actual_start_at")),
                name="ascent_actual_dates_in_order",
            ),
        ]

    def __str__(self):
        return f"{self.mountain} ({self.planned_start_at:%Y-%m-%d})"

    @property
    def planned_duration(self):
        return self.planned_end_at - self.planned_start_at

    @property
    def actual_duration(self):
        if self.actual_end_at and self.actual_start_at:
            return self.actual_end_at - self.actual_start_at
        return None


class Participation(models.Model):
    climber = models.ForeignKey(Climber, on_delete=models.PROTECT, related_name="participations")
    ascent = models.ForeignKey(Ascent, on_delete=models.CASCADE, related_name="participations")
    summit_reached = models.BooleanField(null=True, blank=True)
    incident = models.TextField(blank=True, default="")

    class Meta:
        db_table = "participation"
        ordering = ["pk"]
        constraints = [
            models.UniqueConstraint(fields=["ascent", "climber"], name="one_participation_per_ascent"),
        ]
