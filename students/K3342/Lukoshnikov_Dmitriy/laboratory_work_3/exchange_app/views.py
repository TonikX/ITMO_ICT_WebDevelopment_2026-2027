from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from .models import *
from .serializers import *
from rest_framework import mixins
from rest_framework.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from .services import ship_deal, pay_contribution


class ExchangeModelViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError('Объект связан с другими записями')



class ExchangeReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]


class BrokerageOfficeViewSet(ExchangeModelViewSet):
    queryset = BrokerageOffice.objects.all()
    serializer_class = BrokerageOfficeSerializer


class BrokerViewSet(ExchangeModelViewSet):
    queryset = Broker.objects.all()
    serializer_class = BrokerSerializer


class TradingSessionViewSet(ExchangeModelViewSet):
    queryset = TradingSession.objects.all()
    serializer_class = TradingSessionSerializer


class ProductTypeViewSet(ExchangeModelViewSet):
    queryset = ProductType.objects.all()
    serializer_class = ProductTypeSerializer


class MeasurementUnitViewSet(ExchangeModelViewSet):
    queryset = MeasurementUnit.objects.all()
    serializer_class = MeasurementUnitSerializer


class ManufacturerViewSet(ExchangeModelViewSet):
    queryset = Manufacturer.objects.all()
    serializer_class = ManufacturerSerializer

    @action(detail=True, methods=['get'])
    def products(self, request, pk=None):
        manufacturer = self.get_object()
        serializer = ManufacturerProductsSerializer(manufacturer)
        return Response(serializer.data)


class ProductViewSet(ExchangeModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class LotViewSet(ExchangeModelViewSet):
    queryset = Lot.objects.all()
    serializer_class = LotSerializer

    @action(detail=True, methods=['get'])
    def details(self, request, pk=None):
        lot = self.get_object()
        serializer = LotNestedSerializer(lot)
        return Response(serializer.data)


class LotItemViewSet(ExchangeModelViewSet):
    queryset = LotItem.objects.all()
    serializer_class = LotItemSerializer

    def perform_destroy(self, instance):
        if instance.lot.status == 'sold':
            raise ValidationError('Нельзя удалить товар из проданной партии')
        super().perform_destroy(instance)



class DealViewSet(mixins.CreateModelMixin, ExchangeReadOnlyViewSet):
    queryset = Deal.objects.all()
    serializer_class = DealSerializer

    @action(detail=True, methods=['post'])
    def ship(self, request, pk=None):
        serializer = ShipmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        deal = ship_deal(self.get_object(), serializer.validated_data['shipped_on'])
        return Response(DealSerializer(deal).data)


class OfficeContributionViewSet(mixins.CreateModelMixin, ExchangeReadOnlyViewSet):
    queryset = OfficeContribution.objects.all()
    serializer_class = OfficeContributionSerializer

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        serializer = PaymentDateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        contribution = pay_contribution(self.get_object(), serializer.validated_data['paid_on'])
        return Response(OfficeContributionSerializer(contribution).data)


class BrokerPaymentViewSet(ExchangeReadOnlyViewSet):
    queryset = BrokerPayment.objects.all()
    serializer_class = BrokerPaymentSerializer


class ManufacturerPaymentViewSet(ExchangeReadOnlyViewSet):
    queryset = ManufacturerPayment.objects.all()
    serializer_class = ManufacturerPaymentSerializer
