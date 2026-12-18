"""REST API рекламного агентства на Generic ViewSet."""

from datetime import date

from django.db.models import Count, DecimalField, F, Sum
from django.utils.dateparse import parse_date
from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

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


def _date_param(request, name):
    value = request.query_params.get(name)
    if not value:
        return None
    parsed = parse_date(value)
    if parsed is None:
        raise ValidationError({name: 'Ожидается дата в формате YYYY-MM-DD.'})
    return parsed


def _int_param(request, name):
    value = request.query_params.get(name)
    if not value:
        return None
    try:
        return int(value)
    except ValueError as exc:
        raise ValidationError({name: 'Ожидается целое число.'}) from exc


def _quarter_range(year, quarter):
    start_month = (quarter - 1) * 3 + 1
    end_month = start_month + 3
    start = date(year, start_month, 1)
    if end_month > 12:
        end = date(year + 1, 1, 1)
    else:
        end = date(year, end_month, 1)
    return start, end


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
        queryset = Service.objects.select_related(
            'service_type', 'unit',
        ).prefetch_related('materials')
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
        queryset = Order.objects.select_related(
            'client',
        ).prefetch_related('items')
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


class CompletedWorksView(APIView):
    """Список выполненных работ с датой оплаты, клиентом и исполнителем."""

    def get(self, request):
        date_from = _date_param(request, 'date_from')
        date_to = _date_param(request, 'date_to')
        queryset = OrderItem.objects.filter(
            order__payment__paid_date__isnull=False,
        ).select_related('order__payment', 'order__client', 'service', 'executor')
        if date_from:
            queryset = queryset.filter(order__payment__paid_date__gte=date_from)
        if date_to:
            queryset = queryset.filter(order__payment__paid_date__lte=date_to)
        results = list(queryset.values(
            paid_date=F('order__payment__paid_date'),
            client=F('order__client__company_name'),
            service_code=F('service__code'),
            service_name=F('service__name'),
            executor_last_name=F('executor__last_name'),
        ).order_by('order__payment__paid_date'))
        return Response({'count': len(results), 'results': results})


class PaymentOrdersAnalyticsView(APIView):
    """Платёжные поручения за период с услугами и признаком оплаты."""

    def get(self, request):
        date_from = _date_param(request, 'date_from')
        date_to = _date_param(request, 'date_to')
        paid = request.query_params.get('paid')
        queryset = PaymentOrder.objects.select_related(
            'order__client',
        ).prefetch_related('order__items__service')
        if date_from:
            queryset = queryset.filter(issued_date__gte=date_from)
        if date_to:
            queryset = queryset.filter(issued_date__lte=date_to)
        if paid is not None:
            queryset = queryset.filter(paid_date__isnull=paid.lower() != 'true')

        results = []
        for payment in queryset:
            results.append({
                'number': payment.number,
                'issued_date': payment.issued_date,
                'amount': payment.amount,
                'paid_date': payment.paid_date,
                'is_paid': payment.is_paid,
                'client': payment.order.client.company_name,
                'order_status': payment.order.status,
                'services': [
                    {
                        'code': item.service.code,
                        'name': item.service.name,
                        'quantity': item.quantity,
                        'unit_price': item.unit_price,
                        'subtotal': item.subtotal,
                    }
                    for item in payment.order.items.all()
                ],
            })
        return Response({'count': len(results), 'results': results})


class ServicesByTypeView(APIView):
    """Номенклатура услуг, сгруппированная по видам."""

    def get(self, request):
        service_types = ServiceType.objects.annotate(
            services_count=Count('services'),
        ).prefetch_related('services__unit', 'services__materials')
        results = [
            {
                'service_type': service_type.name,
                'services_count': service_type.services_count,
                'services': ServiceSerializer(
                    service_type.services.all(), many=True,
                ).data,
            }
            for service_type in service_types
        ]
        return Response({'count': len(results), 'results': results})


class ClientOrdersView(APIView):
    """Заявки клиентов за период, сгруппированные по заказчику."""

    def get(self, request):
        date_from = _date_param(request, 'date_from')
        date_to = _date_param(request, 'date_to')
        client = _int_param(request, 'client')
        queryset = Order.objects.select_related(
            'client',
        ).prefetch_related('items__service').order_by(
            'client__company_name', 'order_date',
        )
        if client:
            queryset = queryset.filter(client_id=client)
        if date_from:
            queryset = queryset.filter(order_date__gte=date_from)
        if date_to:
            queryset = queryset.filter(order_date__lte=date_to)

        grouped = {}
        for order in queryset:
            group = grouped.setdefault(order.client_id, {
                'client': order.client.company_name,
                'orders': [],
            })
            group['orders'].append({
                'id': order.id,
                'order_date': order.order_date,
                'contract_date': order.contract_date,
                'status': order.status,
                'note': order.note,
                'total_amount': order.total_amount,
            })
        return Response({
            'count': len(grouped),
            'results': list(grouped.values()),
        })


class ExecutorWorkloadView(APIView):
    """Количество заявок и стоимость работ по каждому исполнителю."""

    def get(self, request):
        date_from = _date_param(request, 'date_from')
        date_to = _date_param(request, 'date_to')
        queryset = OrderItem.objects.all()
        if date_from:
            queryset = queryset.filter(order__order_date__gte=date_from)
        if date_to:
            queryset = queryset.filter(order__order_date__lte=date_to)
        results = list(queryset.values(
            executor_pk=F('executor__id'),
            executor_last_name=F('executor__last_name'),
            executor_first_name=F('executor__first_name'),
        ).annotate(
            orders_count=Count('order', distinct=True),
            items_count=Count('id'),
            total_amount=Sum(
                F('quantity') * F('unit_price'),
                output_field=DecimalField(max_digits=14, decimal_places=2),
            ),
        ).order_by('-total_amount'))
        return Response({'count': len(results), 'results': results})


class QuarterlyReportView(APIView):
    """Отчёт о стоимости выполненных работ по исполнителям за квартал."""

    def get(self, request):
        today = date.today()
        year = _int_param(request, 'year') or today.year
        quarter = _int_param(request, 'quarter') or (today.month - 1) // 3 + 1
        if quarter not in (1, 2, 3, 4):
            raise ValidationError({'quarter': 'Квартал должен быть от 1 до 4.'})

        start, end = _quarter_range(year, quarter)
        queryset = OrderItem.objects.filter(
            order__status='completed',
            order__order_date__gte=start,
            order__order_date__lt=end,
        )
        results = list(queryset.values(
            executor_pk=F('executor__id'),
            executor_last_name=F('executor__last_name'),
            executor_first_name=F('executor__first_name'),
        ).annotate(
            orders_count=Count('order', distinct=True),
            items_count=Count('id'),
            total_amount=Sum(
                F('quantity') * F('unit_price'),
                output_field=DecimalField(max_digits=14, decimal_places=2),
            ),
        ).order_by('-total_amount'))
        total = queryset.aggregate(
            total_amount=Sum(
                F('quantity') * F('unit_price'),
                output_field=DecimalField(max_digits=14, decimal_places=2),
            ),
        )['total_amount'] or 0
        return Response({
            'year': year,
            'quarter': quarter,
            'period': {'from': start, 'to': end},
            'executors': results,
            'total_amount': total,
        })
