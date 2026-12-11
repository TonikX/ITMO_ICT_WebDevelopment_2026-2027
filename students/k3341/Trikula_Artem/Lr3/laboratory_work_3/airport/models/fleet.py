"""Модели компаний, аэропортов, самолётов и ремонтов"""

from django.db import models
from django.db.models import F, Q


class Company(models.Model):
    """Компания, владеющая объектами аэропорта и самолётами"""

    company_id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=150)
    short_name = models.CharField(max_length=80)
    inn = models.CharField(max_length=12, unique=True)

    class Meta:
        db_table = "company"


class Airport(models.Model):
    """Аэропорт с местоположением и часовым поясом"""

    airport_id = models.BigAutoField(primary_key=True)
    company = models.ForeignKey("Company", on_delete=models.PROTECT)
    name = models.CharField(max_length=150)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    timezone = models.CharField(max_length=64)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)

    class Meta:
        db_table = "airport"


class AircraftModel(models.Model):
    """Типовая модель самолёта с техническими характеристиками"""

    model_id = models.BigAutoField(primary_key=True)
    manufacturer = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    aircraft_type = models.CharField(max_length=80)
    nominal_capacity = models.PositiveIntegerField()
    cruise_speed = models.PositiveIntegerField()
    description = models.TextField(blank=True)

    class Meta:
        db_table = "aircraft_model"
        constraints = [
            models.UniqueConstraint(
                fields=["manufacturer", "model"], name="unique_aircraft_model"
            ),
        ]


class Aircraft(models.Model):
    """Отдельный самолёт, идентифицируемый бортовым номером"""

    tail_number = models.CharField(max_length=24, primary_key=True)
    company = models.ForeignKey("Company", on_delete=models.PROTECT)
    model = models.ForeignKey(
        "AircraftModel", on_delete=models.PROTECT, null=True, blank=True
    )
    capacity = models.PositiveIntegerField(null=True, blank=True)
    aircraft_type = models.CharField(max_length=80)
    speed = models.PositiveIntegerField()
    flight_hours = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "aircraft"


class AircraftRepair(models.Model):
    """Период ремонта отдельного самолёта"""

    repair_id = models.BigAutoField(primary_key=True)
    aircraft = models.ForeignKey(
        "Aircraft", on_delete=models.PROTECT, db_column="tail_number"
    )
    started_at = models.DateTimeField()
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "aircraft_repair"
        constraints = [
            models.CheckConstraint(
                condition=Q(finished_at__isnull=True)
                | Q(finished_at__gt=F("started_at")),
                name="repair_dates_order",
            ),
        ]
