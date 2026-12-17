from datetime import timedelta
from decimal import Decimal
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from .models import *
from .serializers import *


class ProductQuantityAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        serializer = DateQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        end_date = serializer.validated_data['date']

        result = LotItem.objects.filter(lot__session__trading_on__lte=end_date).values('product__type_id', 'product__type__name', 'product__unit_id', 'product__unit__symbol').annotate(total_quantity=Sum('quantity')).order_by('product__type__name')

        return Response(list(result))


class TopManufacturerAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        serializer = PeriodQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        start_date = serializer.validated_data['start_date']
        end_date = serializer.validated_data['end_date']

        result = ManufacturerPayment.objects.filter(paid_on__range=(start_date, end_date)).values('manufacturer_id', 'manufacturer__name').annotate(revenue=Sum('amount')).order_by('-revenue', 'manufacturer_id').first()

        return Response(result)


class UnlistedProductsAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        serializer = OfficeQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        office = get_object_or_404(BrokerageOffice, pk=serializer.validated_data['office_id'])

        listed_products = LotItem.objects.filter(lot__broker__office=office).values('product_id')
        products = Product.objects.exclude(id__in=listed_products).order_by('id')

        return Response(ProductSerializer(products, many=True).data)


class ExpiredProductsAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        items = LotItem.objects.filter(lot__deal__shipped_on__isnull=False)
        result = items.values('lot__lot_number', 'product__code', 'product__name', 'product__produced_on', 'product__shelf_life_days', 'lot__deal__shipped_on', 'lot__broker_id', 'lot__broker__full_name', 'lot__broker__office__name')

        expired = []
        for row in result:
            row['expiry_date'] = row['product__produced_on'] + timedelta(days=row.pop('product__shelf_life_days'))
            if row['lot__deal__shipped_on'] > row['expiry_date']:
                expired.append(row)
        return Response(expired)


class BrokerSalaryAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        serializer = SalaryQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        office = get_object_or_404(BrokerageOffice, pk=serializer.validated_data['office_id'])
        month = serializer.validated_data['month']

        brokers = Broker.objects.filter(office=office).order_by('id')
        result = []

        for broker in brokers:
            deals = Deal.objects.filter(lot__broker=broker, signed_on__year=month.year, signed_on__month=month.month)
            total = deals.aggregate(total=Sum('total_amount'))['total'] or Decimal('0')

            commission = BrokerPayment.objects.filter(deal__in=deals).aggregate(total=Sum('amount'))['total'] or Decimal('0')

            contribution = OfficeContribution.objects.filter(broker=broker, office=office, period_month=month).first()
            fee = contribution.amount_due if contribution else broker.monthly_fee

            result.append({
                'broker_id': broker.id,
                'broker': broker.full_name,
                'office': office.name,
                'month': month,
                'total_deals': total,
                'commission': commission,
                'monthly_fee': fee,
                'salary': commission - fee
            })

        return Response(result)


class LatestTradingReportAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        session = TradingSession.objects.filter(status='closed').order_by('-trading_on', '-id').first()

        if not session:
            return Response({'detail': 'Закрытые торги отсутствуют'}, status=404)

        items = LotItem.objects.filter(lot__session=session)

        details = items.values('lot_id', 'lot__lot_number', 'product__name', 'product__type_id', 'product__type__name', 'product__manufacturer_id', 'product__manufacturer__name', 'product__unit_id', 'product__unit__symbol').annotate(quantity=Sum('quantity')).order_by('product__name', 'lot__lot_number')

        totals = items.values('product__name', 'product__type_id', 'product__type__name', 'product__unit_id', 'product__unit__symbol').annotate(total_quantity=Sum('quantity')).order_by('product__name')

        total_by_units = items.values('product__unit_id', 'product__unit__symbol').annotate(total_quantity=Sum('quantity'))

        return Response({
            'session_id': session.id,
            'session_number': session.session_number,
            'trading_on': session.trading_on,
            'lots_count': session.lots.count(),
            'product_types_count': items.values('product__type_id').distinct().count(),
            'product_names_count': items.values('product__name').distinct().count(),
            'details': list(details),
            'totals_by_product': list(totals),
            'total_by_units': list(total_by_units)
        })
