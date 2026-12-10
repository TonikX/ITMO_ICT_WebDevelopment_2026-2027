from copy import copy

from django.core.exceptions import ValidationError as ModelValidationError
from django.db.models import CompositePrimaryKey
from rest_framework import serializers

from . import models


class AirportSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        instance = (
            copy(self.instance) if self.instance is not None else self.Meta.model()
        )
        for field in (
            instance._meta.pk.fields
            if isinstance(instance._meta.pk, CompositePrimaryKey)
            else ()
        ):
            if self.instance is not None and field.name in attrs:
                value = attrs[field.name]
                if value != getattr(self.instance, field.name):
                    raise serializers.ValidationError(
                        {field.name: "Поле входит в первичный ключ."}
                    )
        if self.instance is not None and instance._meta.pk.name in attrs:
            if attrs[instance._meta.pk.name] != self.instance.pk:
                raise serializers.ValidationError(
                    {instance._meta.pk.name: "Первичный ключ нельзя изменить."}
                )
        for name, value in attrs.items():
            setattr(instance, name, value)
        try:
            instance.clean_fields(
                exclude=[
                    field.name
                    for field in instance._meta.fields
                    if field.name not in attrs
                ]
            )
            instance.validate_constraints()
        except ModelValidationError as error:
            raise serializers.ValidationError(error.message_dict) from error
        return attrs


class CompanySerializer(AirportSerializer):
    class Meta:
        model = models.Company
        fields = ["company_id", "name", "short_name", "inn"]


class AirportSerializer(AirportSerializer):
    class Meta:
        model = models.Airport
        fields = [
            "airport_id",
            "company",
            "name",
            "city",
            "country",
            "timezone",
            "latitude",
            "longitude",
        ]


class AircraftModelSerializer(AirportSerializer):
    class Meta:
        model = models.AircraftModel
        fields = [
            "model_id",
            "manufacturer",
            "model",
            "aircraft_type",
            "nominal_capacity",
            "cruise_speed",
            "description",
        ]


class AircraftSerializer(AirportSerializer):
    class Meta:
        model = models.Aircraft
        fields = [
            "tail_number",
            "company",
            "model",
            "capacity",
            "aircraft_type",
            "speed",
            "flight_hours",
            "description",
        ]


class AircraftRepairSerializer(AirportSerializer):
    class Meta:
        model = models.AircraftRepair
        fields = ["repair_id", "aircraft", "started_at", "finished_at"]


class EmployeeSerializer(AirportSerializer):
    class Meta:
        model = models.Employee
        fields = [
            "employee_id",
            "full_name",
            "age",
            "education",
            "experience_months",
            "company",
            "selected_passport",
        ]
        read_only_fields = ("company",)

    def validate(self, attrs):
        passport = attrs.get("selected_passport")
        if passport and (
            self.instance is None or passport.employee_id != self.instance.pk
        ):
            raise serializers.ValidationError(
                {"selected_passport": "Паспорт принадлежит другому сотруднику."}
            )
        return super().validate(attrs)


class EmployeePassportSerializer(AirportSerializer):
    class Meta:
        model = models.EmployeePassport
        fields = [
            "passport_id",
            "employee",
            "passenger",
            "series",
            "number",
            "issued_on",
            "issued_by",
        ]


class EmploymentSerializer(AirportSerializer):
    class Meta:
        model = models.Employment
        fields = ["employee", "company", "hired_on", "dismissed_on"]


class JobPositionSerializer(AirportSerializer):
    class Meta:
        model = models.JobPosition
        fields = [
            "position_id",
            "name",
            "description",
            "required_education",
            "base_rate",
        ]


class EmployeePositionSerializer(AirportSerializer):
    class Meta:
        model = models.EmployeePosition
        fields = ["employee", "position", "started_on", "ended_on"]


class CrewSerializer(AirportSerializer):
    class Meta:
        model = models.Crew
        fields = ["crew_id", "name"]


class CrewMemberSerializer(AirportSerializer):
    class Meta:
        model = models.CrewMember
        fields = ["crew", "employee", "crew_role"]


class RouteSerializer(AirportSerializer):
    class Meta:
        model = models.Route
        fields = [
            "route_id",
            "origin",
            "destination",
            "departure_time",
            "arrival_time",
            "is_active",
            "valid_from",
            "valid_until",
            "aircraft",
        ]


class RouteAircraftModelSerializer(AirportSerializer):
    class Meta:
        model = models.RouteAircraftModel
        fields = ["route", "model"]


class FlightSerializer(AirportSerializer):
    class Meta:
        model = models.Flight
        fields = [
            "flight_number",
            "route",
            "aircraft",
            "company",
            "crew",
            "distance_km",
            "status",
            "notes",
            "planned_departure",
            "planned_arrival",
            "actual_departure",
            "actual_arrival",
        ]


class FlightStopSerializer(AirportSerializer):
    class Meta:
        model = models.FlightStop
        fields = ["flight", "stop_number", "airport", "arrived_at", "departed_at"]


class FlightSeatSerializer(AirportSerializer):
    class Meta:
        model = models.FlightSeat
        fields = [
            "seat_id",
            "flight",
            "seat_class",
            "row",
            "label",
            "status",
            "base_price",
        ]


class FlightCrewSerializer(AirportSerializer):
    class Meta:
        model = models.FlightCrew
        fields = ["flight", "employee", "crew", "cleared_for_flight"]

    def validate(self, attrs):
        def value(field):
            return attrs.get(field, getattr(self.instance, field, None))

        crew = value("crew")
        flight = value("flight")
        employee = value("employee")
        if (
            crew
            and flight
            and employee
            and (
                flight.crew_id != crew.pk
                or not models.CrewMember.objects.filter(
                    crew=crew, employee=employee
                ).exists()
            )
        ):
            raise serializers.ValidationError(
                {"crew": "Сотрудник должен входить в экипаж рейса."}
            )
        return super().validate(attrs)


class PassengerSerializer(AirportSerializer):
    class Meta:
        model = models.Passenger
        fields = ["passenger_id", "full_name", "age"]


class PassengerPassportSerializer(AirportSerializer):
    class Meta:
        model = models.PassengerPassport
        fields = [
            "passport_id",
            "passenger",
            "series",
            "number",
            "issued_on",
            "issued_by",
        ]


class TicketOfficeSerializer(AirportSerializer):
    class Meta:
        model = models.TicketOffice
        fields = ["office_number", "address", "status"]


class BookingOrderSerializer(AirportSerializer):
    class Meta:
        model = models.BookingOrder
        fields = [
            "order_id",
            "office",
            "booked_at",
            "paid_at",
            "payment_status",
            "payment_method",
            "services_cost",
        ]


class TicketSerializer(AirportSerializer):
    class Meta:
        model = models.Ticket
        fields = [
            "ticket_id",
            "order",
            "passenger_passport",
            "flight",
            "seat",
            "discount",
            "price",
            "cancelled_at",
        ]
        read_only_fields = ("cancelled_at",)

    def validate(self, attrs):
        seat = attrs.get("seat")
        flight = attrs.get("flight", getattr(self.instance, "flight", None))
        if self.instance and (
            "seat" in attrs
            or ("flight" in attrs and flight.pk != self.instance.flight_id)
        ):
            raise serializers.ValidationError(
                "Для назначения места используйте действие assign-seat."
            )
        if seat and flight and seat.flight_id != flight.pk:
            raise serializers.ValidationError(
                {"seat": "Место относится к другому рейсу."}
            )
        return super().validate(attrs)


class ServiceSerializer(AirportSerializer):
    class Meta:
        model = models.Service
        fields = [
            "service_id",
            "name",
            "description",
            "max_quantity",
            "conditions",
            "base_price",
        ]


class TicketServiceSerializer(AirportSerializer):
    class Meta:
        model = models.TicketService
        fields = ["ticket", "service", "quantity", "status"]

    def validate(self, attrs):
        service = attrs.get("service", getattr(self.instance, "service", None))
        quantity = attrs.get("quantity", getattr(self.instance, "quantity", None))
        if service and quantity is not None and quantity > service.max_quantity:
            raise serializers.ValidationError(
                {"quantity": "Превышено максимальное количество услуги."}
            )
        return super().validate(attrs)


class FlightDetailSerializer(FlightSerializer):
    stops = FlightStopSerializer(many=True, read_only=True)
    seats = FlightSeatSerializer(many=True, read_only=True)

    class Meta(FlightSerializer.Meta):
        fields = [*FlightSerializer.Meta.fields, "stops", "seats"]


class RouteDetailSerializer(RouteSerializer):
    allowed_models = AircraftModelSerializer(many=True, read_only=True)

    class Meta(RouteSerializer.Meta):
        fields = [*RouteSerializer.Meta.fields, "allowed_models"]


class SeatAssignmentSerializer(serializers.Serializer):
    seat = serializers.PrimaryKeyRelatedField(queryset=models.FlightSeat.objects.all())
