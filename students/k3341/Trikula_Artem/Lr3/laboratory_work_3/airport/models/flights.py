"""Модели маршрутов, рейсов, остановок, мест и назначений экипажа"""

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class Route(models.Model):
    """Маршрут между аэропортами с расписанием и периодом действия"""

    route_id = models.BigAutoField(primary_key=True)
    origin = models.ForeignKey(
        "Airport", on_delete=models.PROTECT, related_name="outbound_routes"
    )
    destination = models.ForeignKey(
        "Airport", on_delete=models.PROTECT, related_name="inbound_routes"
    )
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    is_active = models.BooleanField(default=True)
    valid_from = models.DateField()
    valid_until = models.DateField(null=True, blank=True)
    aircraft = models.ForeignKey(
        "Aircraft", on_delete=models.PROTECT, null=True, blank=True
    )
    allowed_models = models.ManyToManyField(
        "AircraftModel", through="RouteAircraftModel", related_name="routes"
    )

    class Meta:
        db_table = "route"
        constraints = [
            models.CheckConstraint(
                condition=~Q(origin=F("destination")), name="route_distinct_airports"
            ),
            models.CheckConstraint(
                condition=Q(valid_until__isnull=True)
                | Q(valid_until__gte=F("valid_from")),
                name="route_dates_order",
            ),
        ]


class RouteAircraftModel(models.Model):
    """Допуск модели самолёта к выполнению рейсов по маршруту"""

    pk = models.CompositePrimaryKey("route_id", "model_id")
    route = models.ForeignKey("Route", on_delete=models.PROTECT)
    model = models.ForeignKey("AircraftModel", on_delete=models.PROTECT)

    class Meta:
        db_table = "route_aircraft_model"


class Flight(models.Model):
    """Рейс по маршруту с плановым и фактическим временем движения"""

    flight_number = models.CharField(max_length=24, primary_key=True)
    route = models.ForeignKey("Route", on_delete=models.PROTECT, related_name="flights")
    aircraft = models.ForeignKey(
        "Aircraft",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_column="tail_number",
    )
    company = models.ForeignKey("Company", on_delete=models.PROTECT)
    crew = models.ForeignKey("Crew", on_delete=models.PROTECT, null=True, blank=True)
    distance_km = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(
        max_length=24,
        choices=[
            ["planned", "planned"],
            ["departed", "departed"],
            ["arrived", "arrived"],
            ["cancelled", "cancelled"],
        ],
        default="planned",
    )
    notes = models.TextField(blank=True)
    planned_departure = models.DateTimeField()
    planned_arrival = models.DateTimeField()
    actual_departure = models.DateTimeField(null=True, blank=True)
    actual_arrival = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "flight"
        constraints = [
            models.CheckConstraint(
                condition=Q(planned_arrival__gt=F("planned_departure")),
                name="flight_planned_dates_order",
            ),
            models.CheckConstraint(
                condition=Q(actual_arrival__isnull=True)
                | (
                    Q(actual_departure__isnull=False)
                    & Q(actual_arrival__gt=F("actual_departure"))
                ),
                name="flight_actual_dates_order",
            ),
            models.CheckConstraint(
                condition=Q(distance_km__isnull=True) | Q(distance_km__gt=0),
                name="flight_positive_distance",
            ),
            models.UniqueConstraint(
                fields=["flight_number", "crew"], name="flight_crew_pair"
            ),
        ]


class FlightStop(models.Model):
    """Промежуточная остановка рейса с порядковым номером"""

    pk = models.CompositePrimaryKey("flight_id", "stop_number")
    flight = models.ForeignKey(
        "Flight",
        on_delete=models.PROTECT,
        related_name="stops",
        db_column="flight_number",
    )
    stop_number = models.PositiveIntegerField()
    airport = models.ForeignKey("Airport", on_delete=models.PROTECT)
    arrived_at = models.DateTimeField()
    departed_at = models.DateTimeField()

    class Meta:
        db_table = "flight_stop"
        constraints = [
            models.CheckConstraint(
                condition=Q(departed_at__gt=F("arrived_at")), name="stop_dates_order"
            ),
            models.CheckConstraint(
                condition=Q(stop_number__gt=0), name="positive_stop_number"
            ),
        ]


class FlightSeat(models.Model):
    """Место в салоне конкретного рейса с тарифом и статусом"""

    seat_id = models.BigAutoField(primary_key=True)
    flight = models.ForeignKey(
        "Flight",
        on_delete=models.PROTECT,
        related_name="seats",
        db_column="flight_number",
    )
    seat_class = models.CharField(max_length=40)
    row = models.PositiveIntegerField()
    label = models.CharField(max_length=12)
    status = models.CharField(
        max_length=24,
        choices=[
            ["available", "available"],
            ["occupied", "occupied"],
            ["blocked", "blocked"],
        ],
        default="available",
    )
    base_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )

    class Meta:
        db_table = "flight_seat"
        constraints = [
            models.UniqueConstraint(
                fields=["flight", "label"], name="unique_flight_seat_label"
            ),
            models.UniqueConstraint(
                fields=["seat_id", "flight"], name="flight_seat_pair"
            ),
        ]


class FlightCrew(models.Model):
    """Назначение сотрудника в экипаж конкретного рейса"""

    pk = models.CompositePrimaryKey("flight_id", "employee_id")
    flight = models.ForeignKey(
        "Flight",
        on_delete=models.PROTECT,
        related_name="crew_assignments",
        db_column="flight_number",
    )
    employee = models.ForeignKey("Employee", on_delete=models.PROTECT)
    crew = models.ForeignKey("Crew", on_delete=models.PROTECT, null=True, blank=True)
    cleared_for_flight = models.BooleanField(null=True, blank=True)

    class Meta:
        db_table = "flight_crew"
