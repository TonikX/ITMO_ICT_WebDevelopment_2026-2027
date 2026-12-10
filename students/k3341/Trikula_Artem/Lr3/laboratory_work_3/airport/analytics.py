from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import models
from .serializers import FlightSeatSerializer
from .views import active_employments


@api_view(["GET"])
def most_flown_models(request, route_id):
    get_object_or_404(models.Route, pk=route_id)
    counts = (
        models.Flight.objects.filter(
            route_id=route_id,
            actual_departure__isnull=False,
            aircraft__model__isnull=False,
        )
        .values(
            model_id=F("aircraft__model_id"),
            manufacturer=F("aircraft__model__manufacturer"),
            model=F("aircraft__model__model"),
        )
        .annotate(flight_count=Count("pk"))
        .order_by("-flight_count", "model_id")
    )
    maximum = counts.first()
    return Response(
        {
            "route_id": route_id,
            "models": list(counts.filter(flight_count=maximum["flight_count"]))
            if maximum
            else [],
        }
    )


class LoadThresholdSerializer(serializers.Serializer):
    percent = serializers.DecimalField(
        max_digits=7, decimal_places=4, min_value=0, max_value=100
    )


@api_view(["GET"])
def routes_below_load(request):
    params = LoadThresholdSerializer(data=request.query_params)
    params.is_valid(raise_exception=True)
    threshold = params.validated_data["percent"]
    flights = (
        models.Flight.objects.filter(aircraft__capacity__gt=0)
        .annotate(
            sold=Count(
                "tickets",
                filter=Q(
                    tickets__order__paid_at__isnull=False,
                    tickets__cancelled_at__isnull=True,
                ),
            )
        )
        .annotate(sold_percent_numerator=F("sold") * 100)
        .filter(sold_percent_numerator__lt=F("aircraft__capacity") * threshold)
    )
    route_ids = list(
        flights.values_list("route_id", flat=True).order_by("route_id").distinct()
    )
    return Response({"route_ids": route_ids})


@api_view(["GET"])
def free_seats(request, flight_number):
    flight = get_object_or_404(models.Flight, pk=flight_number)
    seats = FlightSeatSerializer(
        flight.seats.filter(status="available", ticket__isnull=True).order_by(
            "row", "label"
        ),
        many=True,
    ).data
    return Response(
        {
            "flight_number": flight_number,
            "has_free_seats": bool(seats),
            "count": len(seats),
            "seats": seats,
        }
    )


@api_view(["GET"])
def aircraft_under_repair(request):
    now = timezone.now()
    count = (
        models.AircraftRepair.objects.filter(started_at__lte=now)
        .filter(Q(finished_at__isnull=True) | Q(finished_at__gt=now))
        .values("aircraft_id")
        .distinct()
        .count()
    )
    return Response({"count": count})


@api_view(["GET"])
def active_employee_count(request, company_id):
    company = get_object_or_404(models.Company, pk=company_id)
    count = (
        active_employments(
            models.Employment.objects.filter(company=company), timezone.localdate()
        )
        .values("employee_id")
        .distinct()
        .count()
    )
    return Response({"company_id": company_id, "count": count})


@api_view(["GET"])
def fleet_report(request, company_id):
    get_object_or_404(models.Company, pk=company_id)
    fleet = (
        models.Aircraft.objects.filter(company_id=company_id)
        .values(
            "model_id",
            manufacturer=F("model__manufacturer"),
            model_name=F("model__model"),
            model_type=F("model__aircraft_type"),
            nominal_capacity=F("model__nominal_capacity"),
            cruise_speed=F("model__cruise_speed"),
            model_description=F("model__description"),
        )
        .annotate(count=Count("pk"))
        .order_by(F("model_id").asc(nulls_last=True))
    )
    groups = list(fleet)
    return Response(
        {
            "company_id": company_id,
            "total": sum(group["count"] for group in groups),
            "models": groups,
        }
    )
