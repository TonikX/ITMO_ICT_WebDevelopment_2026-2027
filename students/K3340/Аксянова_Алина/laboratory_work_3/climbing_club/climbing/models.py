from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Club(models.Model):
    name = models.CharField(max_length=150)
    country = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    contact_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=32)

    def __str__(self):
        return self.name


class Climber(models.Model):
    club = models.ForeignKey(
        Club, on_delete=models.PROTECT, related_name="climbers"
    )
    full_name = models.CharField(max_length=150)
    address = models.TextField()

    def __str__(self):
        return self.full_name


class Mountain(models.Model):
    name = models.CharField(max_length=150)
    country = models.CharField(max_length=100)
    region = models.CharField(max_length=150)
    height_m = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    def __str__(self):
        return self.name


class Route(models.Model):
    mountain = models.ForeignKey(
        Mountain, on_delete=models.PROTECT, related_name="routes"
    )
    name = models.CharField(max_length=150)
    description = models.TextField()

    def __str__(self):
        return self.name


class RoutePoint(models.Model):
    route = models.ForeignKey(
        Route, on_delete=models.CASCADE, related_name="points"
    )
    position = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    name = models.CharField(max_length=150)
    latitude = models.DecimalField(
        max_digits=8,
        decimal_places=5,
        validators=[MinValueValidator(-90), MaxValueValidator(90)],
    )
    longitude = models.DecimalField(
        max_digits=8,
        decimal_places=5,
        validators=[MinValueValidator(-180), MaxValueValidator(180)],
    )

    class Meta:
        ordering = ["route_id", "position"]
        constraints = [
            models.UniqueConstraint(
                fields=["route", "position"], name="unique_route_point_position"
            )
        ]

    def __str__(self):
        return f"{self.position}. {self.name}"


class Team(models.Model):
    name = models.CharField(max_length=120)
    organizer = models.ForeignKey(
        Club, on_delete=models.PROTECT, related_name="organized_teams"
    )
    members = models.ManyToManyField(
        Climber, through="Membership", related_name="teams"
    )

    def __str__(self):
        return self.name


class Membership(models.Model):
    class Outcome(models.TextChoices):
        PLANNED = "planned", "Запланировано"
        STARTED = "started", "Вышел"
        SUMMITED = "summited", "Достиг вершины"
        UNSUCCESSFUL = "unsuccessful", "Не достиг вершины"
        ABSENT = "absent", "Не вышел"

    team = models.ForeignKey(
        Team, on_delete=models.CASCADE, related_name="memberships"
    )
    climber = models.ForeignKey(
        Climber, on_delete=models.PROTECT, related_name="memberships"
    )
    outcome = models.CharField(
        max_length=16, choices=Outcome.choices, default=Outcome.PLANNED
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["team", "climber"], name="unique_team_climber"
            )
        ]

    def __str__(self):
        return f"{self.climber} — {self.team}"


class Ascent(models.Model):
    class Outcome(models.TextChoices):
        SUMMITED = "summited", "Вершина достигнута"
        UNSUCCESSFUL = "unsuccessful", "Вершина не достигнута"
        CANCELLED = "cancelled", "Отменено"

    route = models.ForeignKey(
        Route, on_delete=models.PROTECT, related_name="ascents"
    )
    team = models.OneToOneField(
        Team, on_delete=models.PROTECT, related_name="ascent"
    )
    planned_start = models.DateTimeField()
    planned_end = models.DateTimeField()
    actual_start = models.DateTimeField(null=True, blank=True)
    actual_end = models.DateTimeField(null=True, blank=True)
    outcome = models.CharField(
        max_length=16, choices=Outcome.choices, null=True, blank=True
    )
    group_notes = models.TextField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_ascents",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(planned_end__gt=models.F("planned_start")),
                name="ascent_planned_end_after_start",
            ),
            models.CheckConstraint(
                check=(
                    models.Q(actual_end__isnull=True)
                    | (
                        models.Q(actual_start__isnull=False)
                        & models.Q(actual_end__gt=models.F("actual_start"))
                    )
                ),
                name="ascent_actual_end_after_start",
            ),
        ]

    @property
    def planned_duration(self):
        return self.planned_end - self.planned_start

    @property
    def actual_duration(self):
        if self.actual_start and self.actual_end:
            return self.actual_end - self.actual_start
        return None

    def __str__(self):
        return f"{self.team} — {self.route}"


class Incident(models.Model):
    class Kind(models.TextChoices):
        INJURY = "injury", "Травма"
        MISSING = "missing", "Пропал без вести"
        FATALITY = "fatality", "Летальный исход"
        OTHER = "other", "Другое"

    membership = models.ForeignKey(
        Membership, on_delete=models.PROTECT, related_name="incidents"
    )
    kind = models.CharField(max_length=24, choices=Kind.choices)
    occurred_at = models.DateTimeField()
    details = models.TextField()

    def __str__(self):
        return f"{self.get_kind_display()} — {self.membership}"