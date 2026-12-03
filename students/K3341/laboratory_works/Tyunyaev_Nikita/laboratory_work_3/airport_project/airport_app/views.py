from django.db.models import Count, ExpressionWrapper, F, FloatField, Q
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    Aircraft,
    AircraftType,
    Airline,
    Crew,
    CrewAdmission,
    CrewMember,
    Employee,
    Flight,
    Route,
    TransitStop,
)
from .serializers import (
    AircraftSerializer,
    AircraftTypeSerializer,
    AirlineNestedSerializer,
    AirlineSerializer,
    CrewAdmissionSerializer,
    CrewMemberSerializer,
    CrewNestedSerializer,
    CrewSerializer,
    EmployeeSerializer,
    FlightNestedSerializer,
    FlightSerializer,
    RouteNestedSerializer,
    RouteSerializer,
    TransitStopSerializer,
)


class AirlineViewSet(viewsets.ModelViewSet):
    """CRUD для авиакомпаний."""

    queryset = Airline.objects.all()
    serializer_class = AirlineSerializer
    search_fields = ["name", "iata_code", "country"]
    filterset_fields = ["is_owner", "country"]


class AircraftTypeViewSet(viewsets.ModelViewSet):
    """CRUD для типов (марок) самолётов."""

    queryset = AircraftType.objects.all()
    serializer_class = AircraftTypeSerializer
    search_fields = ["name", "manufacturer"]


class AircraftViewSet(viewsets.ModelViewSet):
    """CRUD для самолётов (бортов)."""

    queryset = Aircraft.objects.select_related("aircraft_type", "airline").all()
    serializer_class = AircraftSerializer
    filterset_fields = ["status", "airline", "aircraft_type"]
    search_fields = ["tail_number", "aircraft_type__name", "airline__name"]


class EmployeeViewSet(viewsets.ModelViewSet):
    """CRUD для работников + операции приёма на работу (hire) и увольнения (fire)."""

    queryset = Employee.objects.select_related("airline").all()
    serializer_class = EmployeeSerializer
    filterset_fields = ["airline", "position", "education", "is_employed"]
    search_fields = ["full_name", "passport_data"]

    @action(detail=True, methods=["post"], url_path="fire")
    def fire(self, request, pk=None):
        employee = self.get_object()
        if not employee.is_employed:
            return Response(
                {"detail": "Сотрудник уже уволен."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        fire_date = request.data.get("fired_at")
        employee.fire(fire_date=fire_date)
        return Response(EmployeeSerializer(employee).data)

    @action(detail=True, methods=["post"], url_path="hire")
    def hire(self, request, pk=None):
        employee = self.get_object()
        if employee.is_employed:
            return Response(
                {"detail": "Сотрудник уже числится в штате."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        hire_date = request.data.get("hired_at")
        employee.hire(hire_date=hire_date)
        return Response(EmployeeSerializer(employee).data)


class RouteViewSet(viewsets.ModelViewSet):
    """CRUD для маршрутов."""

    queryset = Route.objects.prefetch_related("allowed_aircraft_types").all()
    serializer_class = RouteSerializer
    search_fields = ["code", "departure_city", "destination_city"]


class CrewViewSet(viewsets.ModelViewSet):
    """CRUD для экипажей."""

    queryset = Crew.objects.select_related("airline").all()
    serializer_class = CrewSerializer
    filterset_fields = ["airline"]
    search_fields = ["name"]


class CrewMemberViewSet(viewsets.ModelViewSet):
    """CRUD для назначений сотрудников в экипажи (M2M through)."""

    queryset = CrewMember.objects.select_related("crew", "employee").all()
    serializer_class = CrewMemberSerializer
    filterset_fields = ["crew", "employee", "role_in_crew"]


class FlightViewSet(viewsets.ModelViewSet):
    """CRUD для рейсов + проверка свободных мест."""

    queryset = Flight.objects.select_related(
        "route", "aircraft", "aircraft__aircraft_type", "aircraft__airline", "crew"
    ).prefetch_related("transit_stops", "crew_admissions")
    serializer_class = FlightSerializer
    filterset_fields = ["route", "aircraft", "crew"]
    search_fields = ["flight_number", "route__code", "route__destination_city"]

    @action(detail=True, methods=["get"], url_path="available-seats", permission_classes=[AllowAny])
    def available_seats(self, request, pk=None):
        flight = self.get_object()
        return Response(
            {
                "flight_id": flight.id,
                "flight_number": flight.flight_number,
                "route": str(flight.route),
                "total_seats": flight.total_seats,
                "tickets_sold": flight.tickets_sold,
                "available_seats": flight.available_seats,
                "has_available_seats": flight.available_seats > 0,
                "occupancy_percent": flight.occupancy_percent,
            }
        )


class TransitStopViewSet(viewsets.ModelViewSet):
    """CRUD для транзитных посадок рейсов."""

    queryset = TransitStop.objects.select_related("flight").all()
    serializer_class = TransitStopSerializer
    filterset_fields = ["flight"]
    search_fields = ["city", "flight__flight_number"]


class CrewAdmissionViewSet(viewsets.ModelViewSet):
    """CRUD для допусков членов экипажей к рейсам."""

    queryset = CrewAdmission.objects.select_related("flight", "employee").all()
    serializer_class = CrewAdmissionSerializer
    filterset_fields = ["flight", "employee", "is_admitted", "medical_check_passed"]


# ---------------------------------------------------------------------------
# Dedicated Nested GET Views (1:N and M2M)
# ---------------------------------------------------------------------------


class AirlineNestedListView(generics.ListAPIView):
    """GET-запрос (1:N): Авиакомпании с вложенными самолётами и сотрудниками."""

    permission_classes = [IsAuthenticatedOrReadOnly]
    queryset = Airline.objects.prefetch_related("aircrafts__aircraft_type", "employees").all()
    serializer_class = AirlineNestedSerializer


class FlightNestedListView(generics.ListAPIView):
    """GET-запрос (1:N и M2M): Рейсы со вложенными транзитными посадками (1:N), маршрутом, бортом, экипажем и допусками."""

    permission_classes = [IsAuthenticatedOrReadOnly]
    queryset = Flight.objects.select_related(
        "route", "aircraft", "aircraft__aircraft_type", "aircraft__airline", "crew", "crew__airline"
    ).prefetch_related(
        "route__allowed_aircraft_types",
        "crew__crew_memberships__employee__airline",
        "transit_stops",
        "crew_admissions__employee__airline",
    )
    serializer_class = FlightNestedSerializer


class FlightNestedDetailView(generics.RetrieveAPIView):
    """GET-запрос по ID: Полная вложенная информация о рейсе."""

    permission_classes = [IsAuthenticatedOrReadOnly]
    queryset = FlightNestedListView.queryset
    serializer_class = FlightNestedSerializer


class RouteNestedListView(generics.ListAPIView):
    """GET-запрос (M2M): Маршруты со списком допустимых типов самолётов."""

    permission_classes = [IsAuthenticatedOrReadOnly]
    queryset = Route.objects.prefetch_related("allowed_aircraft_types").all()
    serializer_class = RouteNestedSerializer


class CrewNestedListView(generics.ListAPIView):
    """GET-запрос (M2M): Экипажи со списком сотрудников и их ролей."""

    permission_classes = [IsAuthenticatedOrReadOnly]
    queryset = Crew.objects.select_related("airline").prefetch_related(
        "crew_memberships__employee__airline"
    )
    serializer_class = CrewNestedSerializer


# ---------------------------------------------------------------------------
# Analytical Queries & Owner Fleet Report (Variant 14)
# ---------------------------------------------------------------------------


class MostFrequentAircraftTypeView(APIView):
    """Запрос 1: Марка самолёта, которая чаще всего летает по заданному маршруту (или по всем маршрутам)."""

    permission_classes = [AllowAny]

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="route_id",
                description="ID маршрута (если не указан, выводится по всем маршрутам)",
                required=False,
                type=int,
            )
        ],
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        route_id = request.query_params.get("route_id")
        flights = Flight.objects.select_related("route", "aircraft__aircraft_type")

        if route_id:
            route = get_object_or_404(Route, pk=route_id)
            stats = list(
                flights.filter(route=route)
                .values(
                    aircraft_type_id=F("aircraft__aircraft_type__id"),
                    aircraft_type_name=F("aircraft__aircraft_type__name"),
                    manufacturer=F("aircraft__aircraft_type__manufacturer"),
                )
                .annotate(flights_count=Count("id"))
                .order_by("-flights_count", "aircraft_type_name")
            )
            return Response(
                {
                    "route": {
                        "id": route.id,
                        "code": route.code,
                        "departure_city": route.departure_city,
                        "destination_city": route.destination_city,
                    },
                    "most_frequent_aircraft_type": stats[0] if stats else None,
                    "breakdown": stats,
                }
            )

        routes = Route.objects.all()
        results = []
        for route in routes:
            stats = list(
                flights.filter(route=route)
                .values(
                    aircraft_type_id=F("aircraft__aircraft_type__id"),
                    aircraft_type_name=F("aircraft__aircraft_type__name"),
                    manufacturer=F("aircraft__aircraft_type__manufacturer"),
                )
                .annotate(flights_count=Count("id"))
                .order_by("-flights_count", "aircraft_type_name")
            )
            results.append(
                {
                    "route_id": route.id,
                    "route_code": route.code,
                    "route_name": f"{route.departure_city} -> {route.destination_city}",
                    "most_frequent_aircraft_type": stats[0] if stats else None,
                }
            )
        return Response({"routes": results})


class UnderfilledRoutesView(APIView):
    """Запрос 2: Маршруты, по которым летают рейсы, заполненные менее чем на XX %."""

    permission_classes = [AllowAny]

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="percent",
                description="Порог заполненности в процентах (по умолчанию 50)",
                required=False,
                type=float,
            )
        ],
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        try:
            threshold = float(request.query_params.get("percent", 50))
        except ValueError:
            return Response(
                {"detail": "Параметр percent должен быть числом."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        underfilled_flights = (
            Flight.objects.select_related("route", "aircraft", "aircraft__aircraft_type")
            .annotate(
                effective_seats=Coalesce(
                    F("aircraft__seats_count"),
                    F("aircraft__aircraft_type__seats_count"),
                ),
                occupancy_pct=ExpressionWrapper(
                    100.0 * F("tickets_sold") / Coalesce(
                        F("aircraft__seats_count"),
                        F("aircraft__aircraft_type__seats_count"),
                    ),
                    output_field=FloatField(),
                ),
            )
            .filter(occupancy_pct__lt=threshold)
            .order_by("route__code", "occupancy_pct")
        )

        routes_map = {}
        for flight in underfilled_flights:
            route = flight.route
            if route.id not in routes_map:
                routes_map[route.id] = {
                    "route_id": route.id,
                    "code": route.code,
                    "departure_city": route.departure_city,
                    "destination_city": route.destination_city,
                    "distance_km": route.distance_km,
                    "underfilled_flights": [],
                }
            routes_map[route.id]["underfilled_flights"].append(
                {
                    "flight_id": flight.id,
                    "flight_number": flight.flight_number,
                    "tickets_sold": flight.tickets_sold,
                    "total_seats": flight.effective_seats,
                    "occupancy_percent": round(flight.occupancy_pct, 2),
                }
            )

        return Response(
            {
                "threshold_percent": threshold,
                "routes_count": len(routes_map),
                "routes": list(routes_map.values()),
            }
        )


class FlightAvailableSeatsView(APIView):
    """Запрос 3: Определить наличие свободных мест на заданный рейс."""

    permission_classes = [AllowAny]

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request, flight_id):
        flight = get_object_or_404(
            Flight.objects.select_related("route", "aircraft", "aircraft__aircraft_type"),
            pk=flight_id,
        )
        return Response(
            {
                "flight_id": flight.id,
                "flight_number": flight.flight_number,
                "route": f"{flight.route.departure_city} -> {flight.route.destination_city}",
                "total_seats": flight.total_seats,
                "tickets_sold": flight.tickets_sold,
                "available_seats": flight.available_seats,
                "has_available_seats": flight.available_seats > 0,
                "occupancy_percent": flight.occupancy_percent,
            }
        )


class AircraftsInRepairView(APIView):
    """Запрос 4: Определить количество самолётов, находящихся в ремонте."""

    permission_classes = [AllowAny]

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        qs = Aircraft.objects.select_related("aircraft_type", "airline").filter(
            status=Aircraft.STATUS_REPAIR
        )
        return Response(
            {
                "in_repair_count": qs.count(),
                "aircrafts": AircraftSerializer(qs, many=True).data,
            }
        )


class AirlineEmployeesCountView(APIView):
    """Запрос 5: Определить количество работников компании-авиаперевозчика."""

    permission_classes = [AllowAny]

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="airline_id",
                description="ID авиакомпании (необязательно)",
                required=False,
                type=int,
            )
        ],
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        airline_id = request.query_params.get("airline_id")
        airlines_qs = Airline.objects.annotate(
            active_employees_count=Count(
                "employees", filter=Q(employees__is_employed=True)
            ),
            fired_employees_count=Count(
                "employees", filter=Q(employees__is_employed=False)
            ),
            total_employees_count=Count("employees"),
        )
        if airline_id:
            airlines_qs = airlines_qs.filter(pk=airline_id)

        data = [
            {
                "airline_id": airline.id,
                "name": airline.name,
                "iata_code": airline.iata_code,
                "is_owner": airline.is_owner,
                "active_employees_count": airline.active_employees_count,
                "fired_employees_count": airline.fired_employees_count,
                "total_employees_count": airline.total_employees_count,
            }
            for airline in airlines_qs
        ]
        return Response({"airlines": data})


class OwnerFleetReportView(APIView):
    """Отчёт: О бортах компании-владельца по маркам с характеристикой марки."""

    permission_classes = [AllowAny]

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        owner_airline = Airline.objects.filter(is_owner=True).first()
        if not owner_airline:
            return Response(
                {"detail": "Компания-владелец аэропорта не найдена."},
                status=status.HTTP_404_NOT_FOUND,
            )

        owner_aircrafts = owner_airline.aircrafts.select_related("aircraft_type").all()
        types_stats = (
            AircraftType.objects.filter(aircrafts__airline=owner_airline)
            .distinct()
            .annotate(
                total_count=Count("aircrafts", filter=Q(aircrafts__airline=owner_airline)),
                in_service_count=Count(
                    "aircrafts",
                    filter=Q(
                        aircrafts__airline=owner_airline,
                        aircrafts__status=Aircraft.STATUS_IN_SERVICE,
                    ),
                ),
                in_repair_count=Count(
                    "aircrafts",
                    filter=Q(
                        aircrafts__airline=owner_airline,
                        aircrafts__status=Aircraft.STATUS_REPAIR,
                    ),
                ),
            )
            .order_by("name")
        )

        by_type = []
        for atype in types_stats:
            tail_numbers = list(
                owner_aircrafts.filter(aircraft_type=atype).values(
                    "id", "tail_number", "status"
                )
            )
            by_type.append(
                {
                    "aircraft_type_id": atype.id,
                    "brand_name": atype.name,
                    "manufacturer": atype.manufacturer,
                    "seats_count": atype.seats_count,
                    "cruise_speed_kmh": atype.cruise_speed_kmh,
                    "max_range_km": atype.max_range_km,
                    "aircraft_count": atype.total_count,
                    "in_service_count": atype.in_service_count,
                    "in_repair_count": atype.in_repair_count,
                    "aircrafts": tail_numbers,
                }
            )

        return Response(
            {
                "owner_airline": AirlineSerializer(owner_airline).data,
                "total_aircrafts": owner_aircrafts.count(),
                "total_in_service": owner_aircrafts.filter(
                    status=Aircraft.STATUS_IN_SERVICE
                ).count(),
                "total_in_repair": owner_aircrafts.filter(
                    status=Aircraft.STATUS_REPAIR
                ).count(),
                "fleet_by_type": by_type,
            }
        )
