from django.db.models import Q
from djoser.serializers import UserCreateSerializer as DjoserUserCreateSerializer
from djoser.serializers import UserSerializer as DjoserUserSerializer
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from .models import SEAT_COUNT, Airline, Airport, Flight, FlightStatus, Reservation, Review, User
from .queries import flight_occupancy


class UserCreateSerializer(DjoserUserCreateSerializer):
    email = serializers.EmailField()

    class Meta(DjoserUserCreateSerializer.Meta):
        fields = ["id", "username", "email", "password", "first_name", "last_name", "phone_number"]


class CurrentUserSerializer(DjoserUserSerializer):
    email = serializers.EmailField()

    class Meta(DjoserUserSerializer.Meta):
        fields = ["id", "username", "email", "first_name", "last_name", "phone_number", "is_staff"]
        read_only_fields = ["id", "username", "is_staff"]


class AirportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Airport
        fields = ["id", "iata_code", "name", "city"]


class AirlineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Airline
        fields = ["id", "code", "name"]


class ReviewReadSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = Review
        fields = ["id", "flight", "author", "rating", "text", "created_at"]


class ReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["flight", "rating", "text"]


class ReviewEditSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["rating", "text"]


class FlightReadSerializer(serializers.ModelSerializer):
    airline = AirlineSerializer(read_only=True)
    origin = AirportSerializer(read_only=True)
    destination = AirportSerializer(read_only=True)
    occupancy = serializers.SerializerMethodField()

    class Meta:
        model = Flight
        fields = [
            "id", "number", "airline", "origin", "destination",
            "departure_at", "arrival_at", "departure_gate", "status", "occupancy",
        ]

    def get_occupancy(self, flight):
        return flight_occupancy(flight)


class FlightDetailSerializer(FlightReadSerializer):
    reviews = ReviewReadSerializer(many=True, read_only=True)
    available_seats = serializers.SerializerMethodField()

    class Meta(FlightReadSerializer.Meta):
        fields = [*FlightReadSerializer.Meta.fields, "available_seats", "reviews"]

    def get_available_seats(self, flight):
        if flight.status == FlightStatus.CANCELLED:
            return []
        occupied = {reservation.seat_number for reservation in flight.active_reservations}
        return [seat for seat in range(1, SEAT_COUNT + 1) if seat not in occupied]


class FlightWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flight
        fields = [
            "id", "number", "airline", "origin", "destination",
            "departure_at", "arrival_at", "departure_gate", "status",
        ]
        validators = [
            UniqueTogetherValidator(
                queryset=Flight.objects.all(),
                fields=["number", "departure_at"],
                message="Рейс с таким номером и временем вылета уже существует.",
            )
        ]

    def validate(self, attrs):
        origin = attrs.get("origin", getattr(self.instance, "origin_id", None))
        destination = attrs.get("destination", getattr(self.instance, "destination_id", None))
        departure = attrs.get("departure_at", getattr(self.instance, "departure_at", None))
        arrival = attrs.get("arrival_at", getattr(self.instance, "arrival_at", None))

        if getattr(origin, "pk", origin) == getattr(destination, "pk", destination):
            raise serializers.ValidationError({"destination": "Выберите другой аэропорт прилёта."})
        if arrival <= departure:
            raise serializers.ValidationError({"arrival_at": "Прилёт должен быть позже вылета."})
        return attrs


class FlightFilterSerializer(serializers.Serializer):
    airport = serializers.SlugRelatedField(
        slug_field="iata_code", queryset=Airport.objects.all(), required=False
    )
    direction = serializers.ChoiceField(choices=["departure", "arrival"], required=False)
    date = serializers.DateField(required=False)
    airline = serializers.PrimaryKeyRelatedField(queryset=Airline.objects.all(), required=False)
    status = serializers.ChoiceField(choices=FlightStatus.choices, required=False)

    def validate(self, attrs):
        if "direction" in attrs and "airport" not in attrs:
            raise serializers.ValidationError({"airport": "Укажите аэропорт для выбранного направления."})
        return attrs

    def filter_queryset(self, queryset):
        filters = self.validated_data
        airport = filters.get("airport")
        date = filters.get("date")
        direction = filters.get("direction")

        takeoffs = Q()
        arrivals = Q()
        if airport is not None:
            takeoffs &= Q(origin=airport)
            arrivals &= Q(destination=airport)
        if date is not None:
            takeoffs &= Q(departure_at__date=date)
            arrivals &= Q(arrival_at__date=date)
        conditions = {"departure": takeoffs, "arrival": arrivals}

        queryset = queryset.filter(conditions.get(direction, takeoffs | arrivals))
        if "airline" in filters:
            queryset = queryset.filter(airline=filters["airline"])
        if "status" in filters:
            queryset = queryset.filter(status=filters["status"])
        return queryset


class ReservationReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = [
            "id", "flight", "passenger", "seat_number", "status", "created_at",
            "checked_in_at", "cancelled_at", "ticket_number",
        ]


class ReservationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ["flight", "seat_number"]


class ReservationSeatSerializer(serializers.Serializer):
    seat_number = serializers.IntegerField(min_value=1, max_value=SEAT_COUNT)


class PassengerSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name"]


class FlightPassengerSerializer(serializers.ModelSerializer):
    passenger = PassengerSerializer(read_only=True)

    class Meta:
        model = Reservation
        fields = ["passenger", "seat_number", "status"]


class FlightPassengersSerializer(FlightReadSerializer):
    passengers = FlightPassengerSerializer(many=True, source="active_reservations", read_only=True)

    class Meta(FlightReadSerializer.Meta):
        fields = [*FlightReadSerializer.Meta.fields, "passengers"]


class DateRangeSerializer(serializers.Serializer):
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    def validate(self, attrs):
        if attrs["date_from"] > attrs["date_to"]:
            raise serializers.ValidationError({"date_to": "Конец периода должен быть не раньше начала."})
        return attrs
