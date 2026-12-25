"""Public catalog and administrator edits through transactional services."""

from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from api.common import PublicReadAdminWrite
from club.availability import get_availability
from club.models import BilliardType, OpeningHours, Table, Tariff
from club.serializers import (
    BilliardTypeSerializer,
    BilliardTypeTablesSerializer,
    OpeningHoursSerializer,
    TableClientsSerializer,
    TableSerializer,
    TariffSerializer,
)


class CatalogViewSet(viewsets.ModelViewSet):
    http_method_names = ["get", "post", "put", "patch", "head", "options"]
    permission_classes = [PublicReadAdminWrite]


class BilliardTypeViewSet(CatalogViewSet):
    """Billiard disciplines and their descriptions."""

    queryset = BilliardType.objects.all()
    serializer_class = BilliardTypeSerializer

    @action(detail=True, methods=["get"])
    def tables(self, request, pk=None):
        discipline = self.get_object()
        tables = discipline.tables.select_related("billiard_type", "tariff")
        if not request.user.is_staff:
            tables = tables.filter(is_active=True, tariff__is_active=True)
        discipline.visible_tables = tables
        return Response(BilliardTypeTablesSerializer(discipline).data)


class TariffViewSet(CatalogViewSet):
    """Clients see active prices; staff also see historical versions."""

    serializer_class = TariffSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        queryset = Tariff.objects.all()
        return queryset if self.request.user.is_staff else queryset.filter(is_active=True)


class TableViewSet(CatalogViewSet):
    """Table catalog, optional discipline filter and anonymous availability."""

    serializer_class = TableSerializer

    @action(detail=True, methods=["get"], permission_classes=[IsAdminUser])
    def clients(self, request, pk=None):
        table = self.get_object()
        table.unique_clients = table.clients.order_by("pk").distinct()
        return Response(TableClientsSerializer(table).data)

    def get_queryset(self):
        queryset = Table.objects.select_related("billiard_type", "tariff")
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True, tariff__is_active=True)
        discipline = self.request.query_params.get("billiard_type")
        if discipline is not None:
            discipline = serializers.IntegerField(min_value=1).run_validation(discipline)
            queryset = queryset.filter(billiard_type_id=discipline)
        return queryset

    @action(detail=True, methods=["get"])
    def availability(self, request, pk=None):
        """Availability is advisory; creation always checks it again."""
        table = self.get_object()
        day = serializers.DateField().run_validation(request.query_params.get("date"))
        if day < timezone.localdate(timezone=timezone.get_default_timezone()):
            raise serializers.ValidationError({"date": "Укажите сегодняшнюю или будущую дату."})
        return Response(get_availability(table=table, day=day))


class OpeningHoursViewSet(CatalogViewSet):
    queryset = OpeningHours.objects.all()
    serializer_class = OpeningHoursSerializer
    permission_classes = [PublicReadAdminWrite]
    http_method_names = ["get", "patch", "head", "options"]
