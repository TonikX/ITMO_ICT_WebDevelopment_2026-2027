from django.db import IntegrityError, transaction
from django.db.models import Prefetch, ProtectedError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import ACTIVE_RESERVATIONS, Airline, Airport, Flight, FlightStatus, Reservation, ReservationStatus, Review
from .queries import flights_with_occupancy, with_active_reservations
from .serializers import (
    AirlineSerializer,
    AirportSerializer,
    FlightDetailSerializer,
    FlightFilterSerializer,
    FlightPassengersSerializer,
    FlightReadSerializer,
    FlightWriteSerializer,
    ReservationCreateSerializer,
    ReservationReadSerializer,
    ReservationSeatSerializer,
    ReviewCreateSerializer,
    ReviewEditSerializer,
    ReviewReadSerializer,
)


class StaffWritesOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS or request.user.is_staff


class CatalogueViewSet(viewsets.ModelViewSet):
    permission_classes = [StaffWritesOnly]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as error:
            raise ValidationError({"detail": "Эта запись используется в других таблицах."}) from error


class AirportViewSet(CatalogueViewSet):
    queryset = Airport.objects.order_by("iata_code")
    serializer_class = AirportSerializer


class AirlineViewSet(CatalogueViewSet):
    queryset = Airline.objects.order_by("code")
    serializer_class = AirlineSerializer


class FlightViewSet(CatalogueViewSet):
    def get_queryset(self):
        if self.action in ("update", "partial_update", "destroy"):
            return Flight.objects.select_for_update()

        queryset = flights_with_occupancy().order_by("departure_at", "pk")
        if self.action == "list":
            filters = FlightFilterSerializer(data=self.request.query_params)
            filters.is_valid(raise_exception=True)
            queryset = filters.filter_queryset(queryset)
        if self.action in ("retrieve", "passengers"):
            queryset = with_active_reservations(queryset)
        if self.action == "retrieve":
            queryset = queryset.prefetch_related(
                Prefetch("reviews", queryset=Review.objects.select_related("author").order_by("-created_at", "-pk"))
            )
        return queryset

    def get_serializer_class(self):
        if self.action == "list":
            return FlightReadSerializer
        if self.action == "retrieve":
            return FlightDetailSerializer
        if self.action == "passengers":
            return FlightPassengersSerializer
        return FlightWriteSerializer

    def save_flight(self, serializer):
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError as error:
            constraint = getattr(getattr(error.__cause__, "diag", None), "constraint_name", None)
            if constraint != "unique_flight_departure":
                raise
            raise ValidationError({"number": "Рейс с таким номером и временем вылета уже существует."}) from error

    def perform_create(self, serializer):
        self.save_flight(serializer)

    def perform_update(self, serializer):
        self.save_flight(serializer)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["get"], permission_classes=[permissions.IsAdminUser])
    def passengers(self, request, *args, **kwargs):
        return Response(self.get_serializer(self.get_object()).data)


def check_booking_window(flight):
    if flight.status not in (FlightStatus.SCHEDULED, FlightStatus.DELAYED):
        raise ValidationError({"flight": "Статус рейса не допускает операции с бронью."})
    if flight.departure_at <= timezone.now():
        raise ValidationError({"flight": "Время вылета уже наступило."})


def check_seat(flight, seat_number, reservation_id=None):
    if Reservation.objects.filter(
        flight=flight,
        seat_number=seat_number,
        status__in=ACTIVE_RESERVATIONS,
    ).exclude(pk=reservation_id).exists():
        raise ValidationError({"seat_number": "Это место уже занято."})


class ReservationViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Reservation.objects.filter(passenger=self.request.user).order_by("-created_at", "-pk")

    def get_serializer_class(self):
        if self.action == "create":
            return ReservationCreateSerializer
        if self.action in ("update", "partial_update"):
            return ReservationSeatSerializer
        return ReservationReadSerializer

    def get_editable_reservation(self):
        reservation = self.get_object()
        flight = get_object_or_404(Flight.objects.select_for_update(), pk=reservation.flight_id)
        reservation.refresh_from_db()
        if reservation.status != ReservationStatus.BOOKED:
            raise ValidationError({"status": "Операция доступна только для созданной брони."})
        check_booking_window(flight)
        reservation.flight = flight
        return reservation

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        flight = get_object_or_404(
            Flight.objects.select_for_update(), pk=serializer.validated_data["flight"].pk
        )
        check_booking_window(flight)
        if Reservation.objects.filter(
            flight=flight,
            passenger=request.user,
            status__in=ACTIVE_RESERVATIONS,
        ).exists():
            raise ValidationError({"flight": "У вас уже есть действующая бронь на этот рейс."})

        check_seat(flight, serializer.validated_data["seat_number"])
        reservation = serializer.save(flight=flight, passenger=request.user)
        return Response(ReservationReadSerializer(reservation).data, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reservation = self.get_editable_reservation()
        seat_number = serializer.validated_data["seat_number"]
        check_seat(reservation.flight, seat_number, reservation.pk)
        reservation.seat_number = seat_number
        reservation.save(update_fields=["seat_number"])
        return Response(ReservationReadSerializer(reservation).data)

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        reservation = self.get_editable_reservation()
        reservation.status = ReservationStatus.CANCELLED
        reservation.cancelled_at = timezone.now()
        reservation.save(update_fields=["status", "cancelled_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="check-in")
    @transaction.atomic
    def check_in(self, request, *args, **kwargs):
        reservation = self.get_editable_reservation()
        reservation.status = ReservationStatus.CHECKED_IN
        reservation.checked_in_at = timezone.now()
        reservation.ticket_number = f"FB-{reservation.pk:012d}"
        reservation.save(update_fields=["status", "checked_in_at", "ticket_number"])
        return Response(ReservationReadSerializer(reservation).data)


class ReviewViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Review.objects.filter(author=self.request.user).select_related("author").order_by("-created_at", "-pk")

    def get_serializer_class(self):
        if self.action == "create":
            return ReviewCreateSerializer
        if self.action in ("update", "partial_update"):
            return ReviewEditSerializer
        return ReviewReadSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        flight = get_object_or_404(
            Flight.objects.select_for_update(), pk=serializer.validated_data["flight"].pk
        )
        if flight.status != FlightStatus.ARRIVED:
            raise ValidationError({"flight": "Отзыв можно оставить после прилёта."})
        if not Reservation.objects.filter(
            flight=flight, passenger=request.user, status=ReservationStatus.CHECKED_IN
        ).exists():
            raise ValidationError({"flight": "Для отзыва нужна регистрация на этот рейс."})
        if Review.objects.filter(flight=flight, author=request.user).exists():
            raise ValidationError({"flight": "Вы уже оставили отзыв на этот рейс."})

        review = serializer.save(flight=flight, author=request.user)
        return Response(ReviewReadSerializer(review).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        review = self.get_object()
        serializer = self.get_serializer(review, data=request.data, partial=kwargs.get("partial", False))
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(ReviewReadSerializer(review).data)
