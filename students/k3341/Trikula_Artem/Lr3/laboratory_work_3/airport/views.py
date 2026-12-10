from functools import wraps

from django.db import IntegrityError, transaction
from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from . import models
from .serializers import (
    FlightDetailSerializer,
    RouteDetailSerializer,
    SeatAssignmentSerializer,
)


def atomic_write(method):
    @wraps(method)
    def wrapped(*args, **kwargs):
        try:
            with transaction.atomic():
                return method(*args, **kwargs)
        except IntegrityError as error:
            raise serializers.ValidationError(
                "Изменение нарушает уникальность или целостность связанных записей."
            ) from error

    return wrapped


class AirportViewSet(viewsets.ModelViewSet):
    key_fields = ()

    def get_queryset(self):
        return super().get_queryset().order_by("pk")

    def get_object(self):
        if not self.key_fields:
            return super().get_object()
        queryset = self.filter_queryset(self.get_queryset())
        filters = {field: self.kwargs[field] for field in self.key_fields}
        obj = get_object_or_404(queryset, **filters)
        self.check_object_permissions(self.request, obj)
        return obj

    @atomic_write
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @atomic_write
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @atomic_write
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class RouteViewSet(AirportViewSet):
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "retrieve":
            queryset = queryset.prefetch_related("allowed_models")
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return RouteDetailSerializer
        return super().get_serializer_class()


class FlightViewSet(AirportViewSet):
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "retrieve":
            queryset = queryset.prefetch_related(
                Prefetch(
                    "stops", queryset=models.FlightStop.objects.order_by("stop_number")
                ),
                Prefetch(
                    "seats", queryset=models.FlightSeat.objects.order_by("row", "label")
                ),
            )
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return FlightDetailSerializer
        return super().get_serializer_class()


def active_employments(queryset, on):
    return queryset.filter(hired_on__lte=on).filter(
        Q(dismissed_on__isnull=True) | Q(dismissed_on__gt=on)
    )


def sync_employer(employee):
    company_id = (
        active_employments(
            models.Employment.objects.filter(employee=employee), timezone.localdate()
        )
        .order_by("-hired_on", "company_id")
        .values_list("company_id", flat=True)
        .first()
    )
    if employee.company_id != company_id:
        employee.company_id = company_id
        employee.save(update_fields=["company"])


class EmploymentViewSet(AirportViewSet):
    def perform_create(self, serializer):
        employee = models.Employee.objects.select_for_update().get(
            pk=serializer.validated_data["employee"].pk
        )
        serializer.save()
        sync_employer(employee)

    def perform_update(self, serializer):
        employee = models.Employee.objects.select_for_update().get(
            pk=serializer.instance.employee_id
        )
        serializer.save()
        sync_employer(employee)

    def perform_destroy(self, instance):
        employee = models.Employee.objects.select_for_update().get(
            pk=instance.employee_id
        )
        instance.delete()
        sync_employer(employee)


class FlightSeatViewSet(AirportViewSet):
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action in {"update", "partial_update", "destroy"}:
            queryset = queryset.select_for_update()
        return queryset

    def perform_update(self, serializer):
        seat = serializer.instance
        if models.Ticket.objects.filter(seat=seat).exists() and (
            serializer.validated_data.get("status", seat.status) != "occupied"
        ):
            raise serializers.ValidationError(
                {"status": "Место закреплено за билетом."}
            )
        serializer.save()


def reserve_seat(seat_id, flight_id):
    seat = get_object_or_404(models.FlightSeat.objects.select_for_update(), pk=seat_id)
    if seat.flight_id != flight_id:
        raise serializers.ValidationError({"seat": "Место относится к другому рейсу."})
    if seat.status != "available" or models.Ticket.objects.filter(seat=seat).exists():
        raise serializers.ValidationError({"seat": "Место недоступно."})
    seat.status = "occupied"
    seat.save(update_fields=["status"])
    return seat


def release_seat(seat_id):
    if seat_id is not None:
        models.FlightSeat.objects.filter(pk=seat_id).update(status="available")


class TicketViewSet(AirportViewSet):
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action in {
            "update",
            "partial_update",
            "destroy",
            "assign_seat",
            "cancel",
        }:
            queryset = queryset.select_for_update()
        return queryset

    def perform_create(self, serializer):
        seat = serializer.validated_data.get("seat")
        if seat:
            seat = reserve_seat(seat.pk, serializer.validated_data["flight"].pk)
        serializer.save(seat=seat)

    def perform_destroy(self, instance):
        seat_id = instance.seat_id
        instance.delete()
        release_seat(seat_id)

    @action(detail=True, methods=["post"], url_path="assign-seat")
    @atomic_write
    def assign_seat(self, request, pk=None):
        ticket = self.get_object()
        if ticket.cancelled_at:
            raise serializers.ValidationError("Билет отменён.")
        payload = SeatAssignmentSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        seat_id = payload.validated_data["seat"].pk
        if ticket.seat_id == seat_id:
            return Response(self.get_serializer(ticket).data)
        old_seat_id = ticket.seat_id
        if old_seat_id:
            # Competing seat swaps must acquire row locks in the same order.
            list(
                models.FlightSeat.objects.select_for_update()
                .filter(pk__in=[old_seat_id, seat_id])
                .order_by("pk")
            )
        ticket.seat = reserve_seat(seat_id, ticket.flight_id)
        ticket.save(update_fields=["seat"])
        release_seat(old_seat_id)
        return Response(self.get_serializer(ticket).data)

    @action(detail=True, methods=["post"])
    @atomic_write
    def cancel(self, request, pk=None):
        ticket = self.get_object()
        if ticket.cancelled_at is None:
            seat_id = ticket.seat_id
            ticket.cancelled_at = timezone.now()
            ticket.seat = None
            ticket.save(update_fields=["cancelled_at", "seat"])
            release_seat(seat_id)
        return Response(self.get_serializer(ticket).data)
