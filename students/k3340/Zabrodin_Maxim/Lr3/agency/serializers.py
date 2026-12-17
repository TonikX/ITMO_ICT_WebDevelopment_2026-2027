from decimal import Decimal

from rest_framework import serializers

from .models import (
    Application,
    ApplicationItem,
    Client,
    Employee,
    Material,
    Service,
    ServiceType,
    PaymentOrder,
)


class ServiceSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ["id", "code", "name", "unit"]


class ApplicationItemSerializer(serializers.ModelSerializer):
    service_details = ServiceSummarySerializer(source="service", read_only=True)
    quantity = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )
    unit_price = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.00"),
    )
    materials = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Material.objects.all(),
        required=False,
    )

    class Meta:
        model = ApplicationItem
        fields = [
            "id",
            "service",
            "service_details",
            "employee",
            "quantity",
            "unit_price",
            "materials",
        ]


class ApplicationSerializer(serializers.ModelSerializer):
    items = ApplicationItemSerializer(many=True, read_only=True)

    class Meta:
        model = Application
        fields = ["id", "client", "created_on", "agreed_on", "status", "items"]
        read_only_fields = ["id", "created_on", "agreed_on", "status"]


class ApplicationSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ["id", "created_on", "agreed_on", "status"]


class ClientSerializer(serializers.ModelSerializer):
    applications = ApplicationSummarySerializer(many=True, read_only=True)

    class Meta:
        model = Client
        fields = ["id", "name", "contact_person", "phone", "email", "applications"]


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ["id", "first_name", "last_name", "phone", "email"]


class ServiceTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceType
        fields = ["id", "name"]


class ServiceSerializer(serializers.ModelSerializer):
    list_price = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.00"),
    )

    class Meta:
        model = Service
        fields = ["id", "service_type", "code", "name", "unit", "list_price"]


class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ["id", "name"]


class PaymentOrderSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(
        source="application.client.name", read_only=True
    )
    items = ApplicationItemSerializer(
        source="application.items", many=True, read_only=True
    )

    class Meta:
        model = PaymentOrder
        fields = [
            "id",
            "number",
            "application",
            "client_name",
            "items",
            "amount",
            "status",
            "issued_on",
            "paid_on",
        ]


class PeriodFilterSerializer(serializers.Serializer):
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)

    def validate(self, attrs):
        date_from = attrs.get("date_from")
        date_to = attrs.get("date_to")
        if date_from and date_to and date_from > date_to:
            raise serializers.ValidationError(
                {"date_to": "Конец периода должен быть не раньше начала."}
            )
        return attrs


class PaymentOrderFilterSerializer(PeriodFilterSerializer):
    status = serializers.ChoiceField(
        choices=PaymentOrder.Status.choices, required=False
    )


class ApplicationFilterSerializer(PeriodFilterSerializer):
    client = serializers.IntegerField(min_value=1, required=False)
    status = serializers.ChoiceField(choices=Application.Status.choices, required=False)


class ServiceCatalogSerializer(ServiceTypeSerializer):
    services = ServiceSerializer(many=True, read_only=True)

    class Meta(ServiceTypeSerializer.Meta):
        fields = ["id", "name", "services"]
