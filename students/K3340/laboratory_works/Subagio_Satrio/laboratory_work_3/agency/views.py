"""REST API рекламного агентства на Generic ViewSet."""

from rest_framework import viewsets

from .models import (
    Client,
    Executor,
    Material,
    Order,
    OrderItem,
    PaymentOrder,
    Service,
    ServiceMaterial,
    ServiceType,
    Unit,
)
from .serializers import (
    ClientSerializer,
    ExecutorSerializer,
    MaterialSerializer,
    OrderItemSerializer,
    OrderSerializer,
    PaymentOrderSerializer,
    ServiceMaterialSerializer,
    ServiceSerializer,
    ServiceTypeSerializer,
    UnitSerializer,
)


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer


class ExecutorViewSet(viewsets.ModelViewSet):
    serializer_class = ExecutorSerializer

    def get_queryset(self):
        queryset = Executor.objects.all()
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        return queryset


class ServiceTypeViewSet(viewsets.ModelViewSet):
    queryset = ServiceType.objects.all()
    serializer_class = ServiceTypeSerializer


class UnitViewSet(viewsets.ModelViewSet):
    queryset = Unit.objects.all()
    serializer_class = UnitSerializer


class MaterialViewSet(viewsets.ModelViewSet):
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer


class ServiceViewSet(viewsets.ModelViewSet):
    serializer_class = ServiceSerializer

    def get_queryset(self):
        queryset = Service.objects.select_related('service_type', 'unit')
        service_type = self.request.query_params.get('service_type')
        if service_type:
            queryset = queryset.filter(service_type_id=service_type)
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        return queryset


class ServiceMaterialViewSet(viewsets.ModelViewSet):
    queryset = ServiceMaterial.objects.select_related('service', 'material')
    serializer_class = ServiceMaterialSerializer


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer

    def get_queryset(self):
        queryset = Order.objects.select_related('client').prefetch_related('items')
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        client = self.request.query_params.get('client')
        if client:
            queryset = queryset.filter(client_id=client)
        return queryset


class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.select_related('order', 'service', 'executor')
    serializer_class = OrderItemSerializer


class PaymentOrderViewSet(viewsets.ModelViewSet):
    queryset = PaymentOrder.objects.select_related('order')
    serializer_class = PaymentOrderSerializer
