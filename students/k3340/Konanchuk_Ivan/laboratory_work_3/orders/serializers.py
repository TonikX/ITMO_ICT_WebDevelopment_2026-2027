from djoser.serializers import UserSerializer
from rest_framework import serializers

from .models import Material, Printer, PrintJob, PrintOrder, PrintOrderItem
from .permissions import is_operator


class CurrentUserSerializer(UserSerializer):
    is_operator = serializers.SerializerMethodField()

    class Meta(UserSerializer.Meta):
        fields = ("id", "username", "email", "is_operator")

    def get_is_operator(self, obj):
        return is_operator(obj)


class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ("id", "name")


class PrinterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Printer
        fields = ("id", "name", "width_mm", "depth_mm", "height_mm", "max_speed_mm_s")


class JobSerializer(serializers.ModelSerializer):
    item_id = serializers.PrimaryKeyRelatedField(source="item", queryset=PrintOrderItem.objects.all())
    printer_id = serializers.PrimaryKeyRelatedField(source="printer", queryset=Printer.objects.all())
    part_name = serializers.CharField(source="item.part_name", read_only=True)
    printer_name = serializers.CharField(source="printer.name", read_only=True)

    class Meta:
        model = PrintJob
        fields = ("id", "item_id", "part_name", "printer_id", "printer_name", "printed_at", "printed_qty")


class ItemSerializer(serializers.ModelSerializer):
    material_id = serializers.PrimaryKeyRelatedField(source="material", queryset=Material.objects.all())

    class Meta:
        model = PrintOrderItem
        fields = ("id", "part_name", "material_id", "quantity")


class OrderInputSerializer(serializers.Serializer):
    items = ItemSerializer(many=True, allow_empty=False)

    def validate(self, attrs):
        forbidden = {"client_id", "operator_id", "status", "created_at", "completed_at"}
        if forbidden.intersection(self.initial_data):
            raise serializers.ValidationError("Владельца, оператора, статус и даты назначает система.")
        return attrs


class OrderItemSerializer(ItemSerializer):
    material_name = serializers.CharField(source="material.name", read_only=True)
    printed_qty = serializers.IntegerField(read_only=True)

    class Meta(ItemSerializer.Meta):
        fields = ItemSerializer.Meta.fields + ("material_name", "printed_qty")


class OperatorItemSerializer(OrderItemSerializer):
    jobs = JobSerializer(many=True, read_only=True)

    class Meta(OrderItemSerializer.Meta):
        fields = OrderItemSerializer.Meta.fields + ("jobs",)


class OrderSerializer(serializers.ModelSerializer):
    client_username = serializers.CharField(source="client.username")
    operator_username = serializers.CharField(source="operator.username", allow_null=True)
    items = OrderItemSerializer(many=True)

    class Meta:
        model = PrintOrder
        fields = ("id", "client_id", "client_username", "operator_id", "operator_username",
                  "status", "created_at", "completed_at", "items")


class OperatorOrderSerializer(OrderSerializer):
    items = OperatorItemSerializer(many=True)
