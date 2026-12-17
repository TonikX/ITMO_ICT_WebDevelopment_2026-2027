from rest_framework import serializers
from .models import *
from .services import create_deal, create_contribution


class BrokerageOfficeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BrokerageOffice
        fields = '__all__'


class BrokerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Broker
        fields = '__all__'


class TradingSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TradingSession
        fields = '__all__'


class ProductTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductType
        fields = '__all__'


class MeasurementUnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = MeasurementUnit
        fields = '__all__'


class ManufacturerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'


class LotSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lot
        fields = '__all__'
        read_only_fields = ['status']

    def validate(self, attrs):
        if self.instance and self.instance.status == 'sold':
            raise serializers.ValidationError('Проданную партию нельзя изменять')
        return attrs


class LotItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = LotItem
        fields = '__all__'

    def validate(self, attrs):
        if self.instance and self.instance.lot.status == 'sold':
            raise serializers.ValidationError('Состав проданной партии нельзя изменять')

        lot = attrs.get('lot') or (self.instance.lot if self.instance else None)

        if lot and lot.status == 'sold':
            raise serializers.ValidationError('Партия уже продана')

        return attrs


class DealSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deal
        fields = '__all__'
        read_only_fields = ['total_amount']

    def create(self, validated_data):
        return create_deal(**validated_data)


class ShipmentSerializer(serializers.Serializer):
    shipped_on = serializers.DateField()



class OfficeContributionSerializer(serializers.ModelSerializer):
    class Meta:
        model = OfficeContribution
        fields = '__all__'
        read_only_fields = ['office', 'amount_due', 'paid_on']

    def create(self, validated_data):
        return create_contribution(**validated_data)


class PaymentDateSerializer(serializers.Serializer):
    paid_on = serializers.DateField()



class BrokerPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = BrokerPayment
        fields = '__all__'


class ManufacturerPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ManufacturerPayment
        fields = '__all__'


class ManufacturerProductsSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True, read_only=True)

    class Meta:
        model = Manufacturer
        fields = '__all__'


class LotItemNestedSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = LotItem
        fields = '__all__'


class LotNestedSerializer(serializers.ModelSerializer):
    broker = BrokerSerializer(read_only=True)
    session = TradingSessionSerializer(read_only=True)
    products = ProductSerializer(many=True, read_only=True)
    items = LotItemNestedSerializer(many=True, read_only=True)

    class Meta:
        model = Lot
        fields = '__all__'


class DateQuerySerializer(serializers.Serializer):
    date = serializers.DateField()


class PeriodQuerySerializer(serializers.Serializer):
    start_date = serializers.DateField()
    end_date = serializers.DateField()

    def validate(self, attrs):
        if attrs['start_date'] > attrs['end_date']:
            raise serializers.ValidationError('Неверный период')
        return attrs


class OfficeQuerySerializer(serializers.Serializer):
    office_id = serializers.IntegerField(min_value=1)


class SalaryQuerySerializer(serializers.Serializer):
    office_id = serializers.IntegerField(min_value=1)
    month = serializers.DateField()

    def validate_month(self, value):
        if value.day != 1:
            raise serializers.ValidationError('Укажите первый день месяца')
        return value

