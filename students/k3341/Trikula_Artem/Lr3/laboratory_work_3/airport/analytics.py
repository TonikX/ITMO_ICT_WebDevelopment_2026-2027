"""Представления аналитики рейсов, персонала и флота"""

from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import models
from .serializers import FlightSeatSerializer
from .views import active_employments

FlownModel = inline_serializer(
    "FlownModel",
    fields={
        "model_id": serializers.IntegerField(),
        "manufacturer": serializers.CharField(),
        "model": serializers.CharField(),
        "flight_count": serializers.IntegerField(),
    },
    many=True,
)

FleetModel = inline_serializer(
    "FleetModel",
    fields={
        "model_id": serializers.IntegerField(allow_null=True),
        "manufacturer": serializers.CharField(allow_null=True),
        "model_name": serializers.CharField(allow_null=True),
        "model_type": serializers.CharField(allow_null=True),
        "nominal_capacity": serializers.IntegerField(allow_null=True),
        "cruise_speed": serializers.IntegerField(allow_null=True),
        "model_description": serializers.CharField(allow_null=True),
        "count": serializers.IntegerField(),
    },
    many=True,
)


@extend_schema(
    responses=inline_serializer(
        "MostFlownModels",
        fields={"route_id": serializers.IntegerField(), "models": FlownModel},
    )
)
@api_view(["GET"])
def most_flown_models(request, route_id):
    """Возвращает все модели самолётов с максимальным числом вылетов на маршруте

    :param request: Входящий HTTP-запрос
    :type request: Request
    :param route_id: Первичный ключ маршрута
    :type route_id: int
    :raises Http404: Маршрут не найден
    :return: Номер маршрута и модели с числом вылетов
    :rtype: Response
    """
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
    """Проверяет процент загрузки в диапазоне от 0 до 100"""

    percent = serializers.DecimalField(
        max_digits=7, decimal_places=4, min_value=0, max_value=100
    )


@extend_schema(
    parameters=[
        OpenApiParameter(
            "percent",
            {"type": "number", "minimum": 0, "maximum": 100},
            required=True,
            description="Порог загрузки от 0 до 100",
        )
    ],
    responses=inline_serializer(
        "RoutesBelowLoad",
        fields={"route_ids": serializers.ListField(child=serializers.IntegerField())},
    ),
)
@api_view(["GET"])
def routes_below_load(request):
    """Возвращает маршруты, где хотя бы один рейс имеет загрузку строго ниже заданной

    Учитывает оплаченные и неотменённые билеты на рейсах с положительной вместимостью

    :param request: Входящий HTTP-запрос
    :type request: Request
    :raises ValidationError: Параметр ``percent`` отсутствует или некорректен
    :return: Уникальные идентификаторы маршрутов
    :rtype: Response
    """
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


@extend_schema(
    responses=inline_serializer(
        "FreeSeats",
        fields={
            "flight_number": serializers.CharField(),
            "has_free_seats": serializers.BooleanField(),
            "count": serializers.IntegerField(),
            "seats": FlightSeatSerializer(many=True),
        },
    )
)
@api_view(["GET"])
def free_seats(request, flight_number):
    """Возвращает свободные места рейса в порядке ряда и обозначения

    :param request: Входящий HTTP-запрос
    :type request: Request
    :param flight_number: Номер рейса
    :type flight_number: str
    :raises Http404: Рейс не найден
    :return: Номер рейса, список свободных мест, их количество и признак наличия
    :rtype: Response
    """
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


@extend_schema(
    responses=inline_serializer(
        "AircraftUnderRepair",
        fields={"count": serializers.IntegerField()},
    )
)
@api_view(["GET"])
def aircraft_under_repair(request):
    """Считает уникальные самолёты, находящиеся в ремонте на текущий момент

    :param request: Входящий HTTP-запрос
    :type request: Request
    :return: Количество самолётов в ремонте
    :rtype: Response
    """
    now = timezone.now()
    count = (
        models.AircraftRepair.objects.filter(started_at__lte=now)
        .filter(Q(finished_at__isnull=True) | Q(finished_at__gt=now))
        .values("aircraft_id")
        .distinct()
        .count()
    )
    return Response({"count": count})


@extend_schema(
    responses=inline_serializer(
        "ActiveEmployeeCount",
        fields={
            "company_id": serializers.IntegerField(),
            "count": serializers.IntegerField(),
        },
    )
)
@api_view(["GET"])
def active_employee_count(request, company_id):
    """Считает уникальных сотрудников с действующим трудоустройством на текущую дату

    :param request: Входящий HTTP-запрос
    :type request: Request
    :param company_id: Первичный ключ компании
    :type company_id: int
    :raises Http404: Компания не найдена
    :return: Идентификатор компании и число сотрудников
    :rtype: Response
    """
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


@extend_schema(
    responses=inline_serializer(
        "FleetReport",
        fields={
            "company_id": serializers.IntegerField(),
            "total": serializers.IntegerField(),
            "models": FleetModel,
        },
    )
)
@api_view(["GET"])
def fleet_report(request, company_id):
    """Группирует самолёты компании по моделям и считает их общее количество

    Самолёты без указанной модели образуют отдельную группу в конце списка

    :param request: Входящий HTTP-запрос
    :type request: Request
    :param company_id: Первичный ключ компании
    :type company_id: int
    :raises Http404: Компания не найдена
    :return: Идентификатор компании, количество самолётов и разбивка по моделям
    :rtype: Response
    """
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
