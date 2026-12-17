from django.db import transaction
from django.db.models.deletion import ProtectedError
from rest_framework.exceptions import ValidationError
from rest_framework.viewsets import ModelViewSet

from .models import Broker, Lot, LotItem, Manufacturer, Office, Product, TradeSession
from .serializers import (
    BrokerSerializer, LotItemSerializer, LotSerializer, ManufacturerSerializer,
    OfficeSerializer, ProductSerializer, TradeSessionSerializer,
)


class ExchangeViewSet(ModelViewSet):
    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError("Эта запись используется в других таблицах.")


class OfficeViewSet(ExchangeViewSet):
    queryset = Office.objects.prefetch_related("brokers").order_by("id")
    serializer_class = OfficeSerializer


class BrokerViewSet(ExchangeViewSet):
    queryset = Broker.objects.order_by("id")
    serializer_class = BrokerSerializer


class ManufacturerViewSet(ExchangeViewSet):
    queryset = Manufacturer.objects.order_by("id")
    serializer_class = ManufacturerSerializer


class ProductViewSet(ExchangeViewSet):
    queryset = Product.objects.order_by("id")
    serializer_class = ProductSerializer


class TradeSessionViewSet(ExchangeViewSet):
    queryset = TradeSession.objects.order_by("-started_at", "-id")
    serializer_class = TradeSessionSerializer


class LotViewSet(ExchangeViewSet):
    queryset = Lot.objects.prefetch_related("items", "products").order_by("id")
    serializer_class = LotSerializer


class LotItemViewSet(ExchangeViewSet):
    queryset = LotItem.objects.order_by("id")
    serializer_class = LotItemSerializer

    @transaction.atomic
    def perform_destroy(self, instance):
        lot = Lot.objects.select_for_update().get(pk=instance.lot_id)
        if not lot.items.exclude(pk=instance.pk).exists():
            raise ValidationError("В партии должна остаться хотя бы одна позиция.")
        instance.delete()
