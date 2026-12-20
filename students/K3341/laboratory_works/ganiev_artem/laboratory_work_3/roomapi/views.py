from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.http import Http404
from django.shortcuts import get_object_or_404
from rest_framework import exceptions, mixins, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from rooms.forms import RoomFilter
from rooms.models import Booking, Building, Feature, Room
from rooms.queries import catalog

from . import serializers
from .permissions import IsStaffOrReadOnly
from .reports import PeriodSerializer, QUERIES


class CatalogViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffOrReadOnly]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as exc:
            raise exceptions.ValidationError({"detail": "Сначала удалите связанные записи."}) from exc


class BuildingViewSet(CatalogViewSet):
    queryset = Building.objects.all()
    serializer_class = serializers.BuildingSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "retrieve":
            queryset = queryset.prefetch_related("rooms")
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return serializers.BuildingDetailSerializer
        return super().get_serializer_class()


class FeatureViewSet(CatalogViewSet):
    queryset = Feature.objects.all()
    serializer_class = serializers.FeatureSerializer


class RoomViewSet(CatalogViewSet):
    queryset = Room.objects.all()
    serializer_class = serializers.RoomSerializer

    def get_queryset(self):
        if self.action != "list":
            return catalog({})
        form = RoomFilter(self.request.query_params)
        if not form.is_valid():
            raise exceptions.ValidationError(dict(form.errors))
        return catalog(form.cleaned_data)


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = serializers.BookingSerializer

    def get_queryset(self):
        owned = self.request.user.bookings.all()
        if self.action in {"update", "partial_update", "destroy"}:
            return owned.select_for_update()
        return owned.select_related("room__building").prefetch_related("room__features")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class StaffBookingViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Booking.objects.select_related("room__building", "owner").prefetch_related("room__features")
    serializer_class = serializers.StaffBookingSerializer
    permission_classes = [IsAdminUser]
    lookup_value_regex = r"[0-9]+"

    @action(detail=True, methods=["post"], serializer_class=serializers.DecisionSerializer)
    @transaction.atomic
    def decide(self, request, pk=None):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = get_object_or_404(Booking.objects.select_for_update(), pk=pk)
        if booking.status != Booking.Status.PENDING:
            raise exceptions.ValidationError({"status": ["Заявка уже рассмотрена."]})
        booking.status = serializer.validated_data["status"]
        booking.save(update_fields=["status"])
        return Response(serializers.StaffBookingSerializer(booking).data)


@api_view(["GET"])
@permission_classes([IsAdminUser])
def stats(request, metric):
    query = QUERIES.get(metric)
    if query is None:
        raise Http404
    period = PeriodSerializer(data=request.query_params)
    period.is_valid(raise_exception=True)
    start, end = period.validated_data["start"], period.validated_data["end"]
    return Response({
        "start": start,
        "end": end,
        "results": query(Booking.objects.filter(day__range=(start, end))),
    })
