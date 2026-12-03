from djoser.serializers import UserCreateSerializer, UserSerializer
from rest_framework import serializers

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
    User,
)


class CustomUserCreateSerializer(UserCreateSerializer):
    class Meta(UserCreateSerializer.Meta):
        model = User
        fields = ("id", "username", "email", "password", "first_name", "last_name", "role", "phone", "department")


class CustomUserSerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        model = User
        fields = ("id", "username", "email", "first_name", "last_name", "role", "phone", "department")


class AircraftTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AircraftType
        fields = "__all__"


class AirlineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Airline
        fields = "__all__"


class AircraftSerializer(serializers.ModelSerializer):
    aircraft_type_name = serializers.CharField(source="aircraft_type.name", read_only=True)
    airline_name = serializers.CharField(source="airline.name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Aircraft
        fields = [
            "id",
            "tail_number",
            "aircraft_type",
            "aircraft_type_name",
            "airline",
            "airline_name",
            "seats_count",
            "flight_speed_kmh",
            "status",
            "status_display",
        ]


class EmployeeSerializer(serializers.ModelSerializer):
    airline_name = serializers.CharField(source="airline.name", read_only=True)
    position_display = serializers.CharField(source="get_position_display", read_only=True)
    education_display = serializers.CharField(source="get_education_display", read_only=True)

    class Meta:
        model = Employee
        fields = [
            "id",
            "full_name",
            "age",
            "education",
            "education_display",
            "experience_years",
            "passport_data",
            "position",
            "position_display",
            "airline",
            "airline_name",
            "is_employed",
            "hired_at",
            "fired_at",
        ]


class AirlineNestedSerializer(serializers.ModelSerializer):
    """Вложенная сериализация для связи 1:N (Авиакомпания -> Самолёты и Сотрудники)."""

    aircrafts = AircraftSerializer(many=True, read_only=True)
    employees = EmployeeSerializer(many=True, read_only=True)

    class Meta:
        model = Airline
        fields = [
            "id",
            "name",
            "iata_code",
            "is_owner",
            "country",
            "created_at",
            "aircrafts",
            "employees",
        ]


class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = "__all__"


class RouteNestedSerializer(serializers.ModelSerializer):
    """Вложенная сериализация для связи M2M (Маршрут <-> Допустимые типы самолётов)."""

    allowed_aircraft_types = AircraftTypeSerializer(many=True, read_only=True)

    class Meta:
        model = Route
        fields = [
            "id",
            "code",
            "departure_city",
            "destination_city",
            "distance_km",
            "allowed_aircraft_types",
        ]


class CrewMemberSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    role_display = serializers.CharField(source="get_role_in_crew_display", read_only=True)

    class Meta:
        model = CrewMember
        fields = ["id", "crew", "employee", "employee_name", "role_in_crew", "role_display"]


class CrewMemberInlineSerializer(serializers.ModelSerializer):
    employee = EmployeeSerializer(read_only=True)
    role_display = serializers.CharField(source="get_role_in_crew_display", read_only=True)

    class Meta:
        model = CrewMember
        fields = ["id", "employee", "role_in_crew", "role_display"]


class CrewSerializer(serializers.ModelSerializer):
    airline_name = serializers.CharField(source="airline.name", read_only=True)

    class Meta:
        model = Crew
        fields = ["id", "name", "airline", "airline_name", "formed_at"]


class CrewNestedSerializer(serializers.ModelSerializer):
    """Вложенная сериализация для связи M2M (Экипаж <-> Члены экипажа)."""

    airline = AirlineSerializer(read_only=True)
    crew_memberships = CrewMemberInlineSerializer(many=True, read_only=True)

    class Meta:
        model = Crew
        fields = ["id", "name", "airline", "formed_at", "crew_memberships"]


class TransitStopSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransitStop
        fields = "__all__"

    def validate(self, attrs):
        if attrs.get("departure_datetime") and attrs.get("arrival_datetime"):
            if attrs["departure_datetime"] < attrs["arrival_datetime"]:
                raise serializers.ValidationError(
                    "Время вылета с транзитной остановки не может быть раньше прилёта."
                )
        return attrs


class CrewAdmissionSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    flight_number = serializers.CharField(source="flight.flight_number", read_only=True)

    class Meta:
        model = CrewAdmission
        fields = [
            "id",
            "flight",
            "flight_number",
            "employee",
            "employee_name",
            "is_admitted",
            "medical_check_passed",
            "checked_at",
            "notes",
        ]


class CrewAdmissionNestedSerializer(serializers.ModelSerializer):
    employee = EmployeeSerializer(read_only=True)

    class Meta:
        model = CrewAdmission
        fields = [
            "id",
            "employee",
            "is_admitted",
            "medical_check_passed",
            "checked_at",
            "notes",
        ]


class FlightSerializer(serializers.ModelSerializer):
    available_seats = serializers.IntegerField(read_only=True)
    total_seats = serializers.IntegerField(read_only=True)
    occupancy_percent = serializers.FloatField(read_only=True)

    class Meta:
        model = Flight
        fields = [
            "id",
            "flight_number",
            "route",
            "aircraft",
            "crew",
            "departure_datetime",
            "arrival_datetime",
            "tickets_sold",
            "total_seats",
            "available_seats",
            "occupancy_percent",
        ]

    def validate(self, attrs):
        departure = attrs.get("departure_datetime") or (
            self.instance.departure_datetime if self.instance else None
        )
        arrival = attrs.get("arrival_datetime") or (
            self.instance.arrival_datetime if self.instance else None
        )
        aircraft = attrs.get("aircraft") or (
            self.instance.aircraft if self.instance else None
        )
        tickets_sold = attrs.get("tickets_sold")
        if tickets_sold is None and self.instance:
            tickets_sold = self.instance.tickets_sold

        if departure and arrival and arrival <= departure:
            raise serializers.ValidationError(
                {"arrival_datetime": "Время прилёта должно быть позже времени вылета."}
            )

        if aircraft and tickets_sold is not None:
            total_seats = aircraft.seats_count or aircraft.aircraft_type.seats_count
            if tickets_sold > total_seats:
                raise serializers.ValidationError(
                    {
                        "tickets_sold": (
                            f"Количество проданных билетов ({tickets_sold}) превышает "
                            f"вместимость самолёта ({total_seats})."
                        )
                    }
                )
        return attrs


class FlightNestedSerializer(serializers.ModelSerializer):
    """Вложенная сериализация рейса: маршрут (M2M), борт, экипаж, транзитные посадки (1:N) и допуски (M2M)."""

    route = RouteNestedSerializer(read_only=True)
    aircraft = AircraftSerializer(read_only=True)
    crew = CrewNestedSerializer(read_only=True)
    transit_stops = TransitStopSerializer(many=True, read_only=True)
    crew_admissions = CrewAdmissionNestedSerializer(many=True, read_only=True)
    total_seats = serializers.IntegerField(read_only=True)
    available_seats = serializers.IntegerField(read_only=True)
    occupancy_percent = serializers.FloatField(read_only=True)

    class Meta:
        model = Flight
        fields = [
            "id",
            "flight_number",
            "route",
            "aircraft",
            "crew",
            "departure_datetime",
            "arrival_datetime",
            "tickets_sold",
            "total_seats",
            "available_seats",
            "occupancy_percent",
            "transit_stops",
            "crew_admissions",
        ]
