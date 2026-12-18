"""Сериализаторы Django REST Framework для моделей агентства."""

from rest_framework import serializers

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
    User,
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id', 'username', 'first_name', 'last_name', 'email',
            'phone', 'role', 'is_staff',
        )
        read_only_fields = ('id', 'is_staff')


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = '__all__'


class ExecutorSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Executor
        fields = '__all__'

    def get_full_name(self, obj):
        return str(obj)


class ServiceTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceType
        fields = '__all__'


class UnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = '__all__'


class MaterialShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ('id', 'name')


class MaterialSerializer(serializers.ModelSerializer):
    services = serializers.StringRelatedField(many=True, read_only=True)

    class Meta:
        model = Material
        fields = '__all__'


class ServiceSerializer(serializers.ModelSerializer):
    service_type_name = serializers.CharField(
        source='service_type.name', read_only=True,
    )
    unit_short_name = serializers.CharField(
        source='unit.short_name', read_only=True,
    )
    materials = MaterialShortSerializer(many=True, read_only=True)

    class Meta:
        model = Service
        fields = '__all__'


class ServiceMaterialSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source='service.name', read_only=True)
    material_name = serializers.CharField(source='material.name', read_only=True)

    class Meta:
        model = ServiceMaterial
        fields = '__all__'


class OrderItemSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source='service.name', read_only=True)
    executor_name = serializers.CharField(source='executor', read_only=True)
    subtotal = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True,
    )

    class Meta:
        model = OrderItem
        fields = '__all__'


class OrderSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.company_name', read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    total_amount = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True,
    )

    class Meta:
        model = Order
        fields = '__all__'


class PaymentOrderSerializer(serializers.ModelSerializer):
    is_paid = serializers.BooleanField(read_only=True)

    class Meta:
        model = PaymentOrder
        fields = '__all__'
