from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from .models import Broker, Lot, LotItem, Manufacturer, Office, Product, TradeSession


def money(amount):
    return str(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


class BrokerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Broker
        fields = "__all__"


class OfficeSerializer(serializers.ModelSerializer):
    brokers = BrokerSerializer(many=True, read_only=True)

    class Meta:
        model = Office
        fields = ["id", "office_name", "brokers"]


class ManufacturerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = "__all__"


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"


class TradeSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TradeSession
        fields = "__all__"


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = LotItem
        fields = ["id", "product", "quantity", "unit_price"]


class LotItemSerializer(ItemSerializer):
    class Meta(ItemSerializer.Meta):
        fields = ["id", "lot", "product", "quantity", "unit_price"]
        validators = [
            UniqueTogetherValidator(queryset=LotItem.objects.all(), fields=["lot", "product"])
        ]

    def validate_lot(self, lot):
        if self.instance and self.instance.lot_id != lot.pk:
            raise serializers.ValidationError("Позицию нельзя переносить в другую партию.")
        return lot


class LotSerializer(serializers.ModelSerializer):
    items = ItemSerializer(many=True, allow_empty=False, required=False)
    products = ProductSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Lot
        fields = [
            "id", "lot_number", "trade_session", "broker", "offered_on",
            "contract_signed_on", "shipped_on", "is_prepaid", "items", "products", "total",
        ]

    def get_total(self, lot):
        amount = sum((item.quantity * item.unit_price for item in lot.items.all()), Decimal(0))
        return money(amount)

    def validate_items(self, items):
        if self.instance:
            raise serializers.ValidationError("Изменяйте состав через /api/lot-items/.")
        if len({item["product"].pk for item in items}) != len(items):
            raise serializers.ValidationError("Товар в партии должен быть указан один раз.")
        return items

    def validate(self, attrs):
        if not self.instance and "items" not in attrs:
            raise serializers.ValidationError({"items": "Добавьте хотя бы один товар."})
        offered = attrs.get("offered_on", getattr(self.instance, "offered_on", None))
        signed = attrs.get("contract_signed_on", getattr(self.instance, "contract_signed_on", None))
        shipped = attrs.get("shipped_on", getattr(self.instance, "shipped_on", None))
        if signed and signed < offered:
            raise serializers.ValidationError({"contract_signed_on": "Договор раньше выставления."})
        if shipped and (not signed or shipped < signed):
            raise serializers.ValidationError({"shipped_on": "Сначала нужно заключить договор."})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        items = validated_data.pop("items")
        lot = Lot.objects.create(**validated_data)
        for item in items:
            LotItem.objects.create(lot=lot, **item)
        return lot
