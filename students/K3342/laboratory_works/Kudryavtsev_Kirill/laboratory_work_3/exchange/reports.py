from decimal import Decimal

from django.db.models import Case, DateField, ExpressionWrapper, F, Q, Sum, When
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Broker, LotItem, Office, Product, TradeSession
from .serializers import ProductSerializer, TradeSessionSerializer, money


class VolumeParams(serializers.Serializer):
    until = serializers.DateField()


class RevenueParams(serializers.Serializer):
    start = serializers.DateField()
    end = serializers.DateField()

    def validate(self, attrs):
        if attrs["start"] > attrs["end"]:
            raise serializers.ValidationError("Начало периода позже конца.")
        return attrs


class OfficeParams(serializers.Serializer):
    office = serializers.PrimaryKeyRelatedField(queryset=Office.objects.all())


class SalaryParams(OfficeParams):
    year = serializers.IntegerField(min_value=1, max_value=9999)
    month = serializers.IntegerField(min_value=1, max_value=12)


@api_view(["GET"])
def volume(request):
    params = VolumeParams(data=request.query_params)
    params.is_valid(raise_exception=True)
    rows = (
        LotItem.objects.filter(lot__offered_on__lte=params.validated_data["until"])
        .values(name=F("product__product_name"), unit=F("product__unit_of_measure"))
        .annotate(amount=Sum("quantity"))
        .order_by("name", "unit")
    )
    return Response(rows)


@api_view(["GET"])
def top_manufacturer(request):
    params = RevenueParams(data=request.query_params)
    params.is_valid(raise_exception=True)
    period = params.validated_data
    paid_on = Case(
        When(lot__is_prepaid=True, then=F("lot__contract_signed_on")),
        default=F("lot__shipped_on"),
    )
    rows = (
        LotItem.objects.annotate(paid_on=paid_on)
        .filter(paid_on__range=(period["start"], period["end"]))
        .values(manufacturer=F("product__manufacturer_id"),
                name=F("product__manufacturer__manufacturer_name"))
        .annotate(revenue=Sum(F("quantity") * F("unit_price")))
        .order_by("-revenue", "manufacturer")
    )
    best = rows.first()
    if not best:
        return Response([])
    leaders = list(rows.filter(revenue=best["revenue"]))
    for row in leaders:
        row["revenue"] = money(row["revenue"])
    return Response(leaders)


@api_view(["GET"])
def unoffered(request):
    params = OfficeParams(data=request.query_params)
    params.is_valid(raise_exception=True)
    office = params.validated_data["office"]
    products = Product.objects.exclude(lots__broker__office=office).order_by("product_code")
    return Response(ProductSerializer(products, many=True).data)


@api_view(["GET"])
def expired(request):
    expiry_date = ExpressionWrapper(
        F("product__produced_on") + F("product__shelf_life_days"), output_field=DateField()
    )
    rows = (
        LotItem.objects.filter(lot__shipped_on__gt=expiry_date)
        .values(
            lot_number=F("lot__lot_number"),
            product_code=F("product__product_code"),
            product_name=F("product__product_name"),
            broker_id=F("lot__broker_id"),
            full_name=F("lot__broker__full_name"),
            office=F("lot__broker__office__office_name"),
        )
        .order_by("lot_number", "product_code")
    )
    return Response(rows)


@api_view(["GET"])
def salaries(request):
    params = SalaryParams(data=request.query_params)
    params.is_valid(raise_exception=True)
    data = params.validated_data
    period = Q(lots__contract_signed_on__year=data["year"],
               lots__contract_signed_on__month=data["month"])
    cost = F("lots__items__quantity") * F("lots__items__unit_price")
    brokers = (
        Broker.objects.filter(office=data["office"])
        .annotate(turnover=Sum(cost, filter=period))
        .order_by("id")
    )
    result = []
    for broker in brokers:
        commission = (broker.turnover or 0) * Decimal("0.10")
        result.append({
            "id": broker.id, "full_name": broker.full_name,
            "salary": money(commission - broker.monthly_office_fee),
        })
    return Response(result)


@api_view(["GET"])
def latest_session(request):
    session = TradeSession.objects.order_by("-started_at", "-id").first()
    items = LotItem.objects.filter(lot__trade_session=session)
    rows = items.values(
        "quantity",
        lot_number=F("lot__lot_number"),
        manufacturer=F("product__manufacturer__manufacturer_name"),
        product_code=F("product__product_code"),
        product_name=F("product__product_name"),
        unit=F("product__unit_of_measure"),
    )
    totals = items.values(unit=F("product__unit_of_measure")).annotate(amount=Sum("quantity"))
    return Response({
        "session": TradeSessionSerializer(session).data if session else None,
        "items": rows.order_by("lot_number", "product_code"),
        "totals": totals.order_by("unit"),
        "name_count": items.values("product__product_name").distinct().count(),
    })
