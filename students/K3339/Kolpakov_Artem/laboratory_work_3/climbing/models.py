from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class Club(models.Model):
    name = models.CharField("Название", max_length=150)
    country = models.CharField("Страна", max_length=100)
    city = models.CharField("Город", max_length=100)
    contact_person = models.CharField("Контактное лицо", max_length=150)
    email = models.EmailField("Электронная почта")
    phone = models.CharField("Телефон", max_length=30)

    class Meta:
        db_table = "club"
        ordering = ["name", "id"]

    def __str__(self):
        return self.name


class Climber(models.Model):
    club = models.ForeignKey(
        Club, on_delete=models.SET_NULL, related_name="climbers", null=True, blank=True,
    )
    full_name = models.CharField("ФИО", max_length=150)
    address = models.TextField("Адрес")

    class Meta:
        db_table = "climber"
        ordering = ["full_name", "id"]

    def __str__(self):
        return self.full_name


class Mountain(models.Model):
    name = models.CharField("Название", max_length=150)
    elevation_m = models.IntegerField("Высота, м", validators=[MinValueValidator(1)])
    country = models.CharField("Страна", max_length=100)
    region = models.CharField("Район", max_length=150)

    class Meta:
        db_table = "mountain"
        ordering = ["name", "id"]
        constraints = [models.CheckConstraint(
            check=Q(elevation_m__gt=0), name="mountain_positive_elevation",
        )]

    def __str__(self):
        return self.name


class Ascent(models.Model):
    # Одно восхождение соответствует одной группе.
    mountain = models.ForeignKey(Mountain, on_delete=models.PROTECT, related_name="ascents")
    route_description = models.TextField("Описание маршрута")
    planned_start_at = models.DateTimeField("Плановое начало")
    planned_end_at = models.DateTimeField("Плановое окончание")
    actual_start_at = models.DateTimeField("Фактическое начало", null=True, blank=True)
    actual_end_at = models.DateTimeField("Фактическое окончание", null=True, blank=True)
    group_success = models.BooleanField("Успех группы", null=True, blank=True)
    group_notes = models.TextField("Примечания о группе", null=True, blank=True)
    climbers = models.ManyToManyField(
        Climber, through="AscentParticipant", related_name="ascents",
    )

    class Meta:
        db_table = "ascent"
        ordering = ["planned_start_at", "id"]
        constraints = [
            models.CheckConstraint(
                check=Q(planned_end_at__gt=F("planned_start_at")),
                name="ascent_planned_dates_order",
            ),
            models.CheckConstraint(
                check=Q(actual_end_at__isnull=True) | (
                    Q(actual_start_at__isnull=False) & Q(actual_end_at__gte=F("actual_start_at"))
                ),
                name="ascent_actual_dates_order",
            ),
        ]

    def __str__(self):
        return f"Группа №{self.pk}: {self.mountain}"


class AscentParticipant(models.Model):
    ascent = models.ForeignKey(Ascent, on_delete=models.CASCADE, related_name="participants")
    climber = models.ForeignKey(Climber, on_delete=models.PROTECT, related_name="participations")
    is_successful = models.BooleanField("Личный результат", null=True, blank=True)
    incident_type = models.CharField("Вид происшествия", max_length=100, null=True, blank=True)
    incident_details = models.TextField("Описание происшествия", null=True, blank=True)

    class Meta:
        db_table = "ascent_participant"
        ordering = ["id"]
        constraints = [models.UniqueConstraint(
            fields=["ascent", "climber"], name="unique_ascent_climber",
        )]

    def __str__(self):
        return f"{self.climber}, группа №{self.ascent_id}"
