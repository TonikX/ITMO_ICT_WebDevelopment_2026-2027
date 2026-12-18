"""Маршруты ресурсов, операций с билетами, аналитики и отчётов аэропорта"""

from datetime import date

from django.urls import include, path, register_converter
from rest_framework.routers import SimpleRouter

from . import analytics, models, serializers
from .views import (
    AirportViewSet,
    EmploymentViewSet,
    FlightSeatViewSet,
    FlightViewSet,
    RouteViewSet,
    TicketViewSet,
)


class DateConverter:
    """Преобразует даты из сегментов URL для поиска по составным ключам"""

    regex = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"

    def to_python(self, value):
        """Разбирает дату в формате ``ГГГГ-ММ-ДД``

        :param value: Сегмент пути с датой
        :type value: str
        :raises ValueError: Некорректная календарная дата
        :return: Календарная дата
        :rtype: date
        """
        return date.fromisoformat(value)

    def to_url(self, value):
        """Форматирует дату для подстановки в URL

        :param value: Календарная дата
        :type value: date
        :return: Дата в формате ISO 8601
        :rtype: str
        """
        return value.isoformat()


register_converter(DateConverter, "date")

RESOURCES = (
    ("companies", models.Company, serializers.CompanySerializer, AirportViewSet, ()),
    ("airports", models.Airport, serializers.AirportSerializer, AirportViewSet, ()),
    (
        "aircraft-models",
        models.AircraftModel,
        serializers.AircraftModelSerializer,
        AirportViewSet,
        (),
    ),
    ("aircraft", models.Aircraft, serializers.AircraftSerializer, AirportViewSet, ()),
    (
        "aircraft-repairs",
        models.AircraftRepair,
        serializers.AircraftRepairSerializer,
        AirportViewSet,
        (),
    ),
    ("employees", models.Employee, serializers.EmployeeSerializer, AirportViewSet, ()),
    (
        "employee-passports",
        models.EmployeePassport,
        serializers.EmployeePassportSerializer,
        AirportViewSet,
        (),
    ),
    (
        "employments",
        models.Employment,
        serializers.EmploymentSerializer,
        EmploymentViewSet,
        (("employee_id", "int"), ("company_id", "int"), ("hired_on", "date")),
    ),
    (
        "job-positions",
        models.JobPosition,
        serializers.JobPositionSerializer,
        AirportViewSet,
        (),
    ),
    (
        "employee-positions",
        models.EmployeePosition,
        serializers.EmployeePositionSerializer,
        AirportViewSet,
        (("employee_id", "int"), ("position_id", "int"), ("started_on", "date")),
    ),
    ("crews", models.Crew, serializers.CrewSerializer, AirportViewSet, ()),
    (
        "crew-members",
        models.CrewMember,
        serializers.CrewMemberSerializer,
        AirportViewSet,
        (("crew_id", "int"), ("employee_id", "int")),
    ),
    ("routes", models.Route, serializers.RouteSerializer, RouteViewSet, ()),
    (
        "route-aircraft-models",
        models.RouteAircraftModel,
        serializers.RouteAircraftModelSerializer,
        AirportViewSet,
        (("route_id", "int"), ("model_id", "int")),
    ),
    ("flights", models.Flight, serializers.FlightSerializer, FlightViewSet, ()),
    (
        "flight-stops",
        models.FlightStop,
        serializers.FlightStopSerializer,
        AirportViewSet,
        (("flight_id", "str"), ("stop_number", "int")),
    ),
    (
        "flight-seats",
        models.FlightSeat,
        serializers.FlightSeatSerializer,
        FlightSeatViewSet,
        (),
    ),
    (
        "flight-crew",
        models.FlightCrew,
        serializers.FlightCrewSerializer,
        AirportViewSet,
        (("flight_id", "str"), ("employee_id", "int")),
    ),
    (
        "passengers",
        models.Passenger,
        serializers.PassengerSerializer,
        AirportViewSet,
        (),
    ),
    (
        "passenger-passports",
        models.PassengerPassport,
        serializers.PassengerPassportSerializer,
        AirportViewSet,
        (),
    ),
    (
        "ticket-offices",
        models.TicketOffice,
        serializers.TicketOfficeSerializer,
        AirportViewSet,
        (),
    ),
    (
        "booking-orders",
        models.BookingOrder,
        serializers.BookingOrderSerializer,
        AirportViewSet,
        (),
    ),
    ("tickets", models.Ticket, serializers.TicketSerializer, TicketViewSet, ()),
    ("services", models.Service, serializers.ServiceSerializer, AirportViewSet, ()),
    (
        "ticket-services",
        models.TicketService,
        serializers.TicketServiceSerializer,
        AirportViewSet,
        (("ticket_id", "int"), ("service_id", "int")),
    ),
)

router = SimpleRouter()
compound_paths = []
for resource, model, serializer_class, base, key in RESOURCES:
    viewset = type(
        f"{model.__name__}Resource",
        (base,),
        {
            "queryset": model.objects.all(),
            "serializer_class": serializer_class,
            "key_fields": tuple(field for field, converter in key),
        },
    )
    if not key:
        if model._meta.pk.get_internal_type() == "BigAutoField":
            viewset.lookup_value_regex = r"[0-9]+"
        router.register(resource, viewset, basename=resource)
        continue
    detail = "/".join(f"<{converter}:{field}>" for field, converter in key)
    compound_paths.extend(
        [
            path(
                f"{resource}/",
                viewset.as_view({"get": "list", "post": "create"}),
                name=f"{resource}-list",
            ),
            path(
                f"{resource}/{detail}/",
                viewset.as_view(
                    {
                        "get": "retrieve",
                        "put": "update",
                        "patch": "partial_update",
                        "delete": "destroy",
                    }
                ),
                name=f"{resource}-detail",
            ),
        ]
    )

urlpatterns = [
    path(
        "analytics/routes/<int:route_id>/most-flown-models/",
        analytics.most_flown_models,
    ),
    path("analytics/routes/below-load/", analytics.routes_below_load),
    path("analytics/flights/<str:flight_number>/free-seats/", analytics.free_seats),
    path("analytics/aircraft-under-repair/", analytics.aircraft_under_repair),
    path(
        "analytics/companies/<int:company_id>/active-employees/",
        analytics.active_employee_count,
    ),
    path("reports/companies/<int:company_id>/fleet/", analytics.fleet_report),
    *compound_paths,
    path("", include(router.urls)),
]
