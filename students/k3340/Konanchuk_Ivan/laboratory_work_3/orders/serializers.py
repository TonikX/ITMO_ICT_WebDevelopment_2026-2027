from djoser.serializers import UserSerializer
from rest_framework import serializers

from .models import Material, PartModel, Printer, PrintJob, PrintOrder, PrintOrderItem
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


class PartModelSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = PartModel
        fields = (
            "id", "name", "file_format", "file_url",
            "width_mm", "depth_mm", "height_mm",
            "layer_height_mm", "infill_percent",
        )


class PartModelSerializer(PartModelSummarySerializer):
    owner_id = serializers.IntegerField(read_only=True)
    owner_username = serializers.CharField(source="owner.username", read_only=True)

    class Meta(PartModelSummarySerializer.Meta):
        fields = ("id", "owner_id", "owner_username") + PartModelSummarySerializer.Meta.fields[1:]

    def validate(self, attrs):
        if {"owner", "owner_id"}.intersection(self.initial_data):
            raise serializers.ValidationError("Владельца 3D-модели назначает система.")
        return attrs


class PrinterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Printer
        fields = ("id", "name", "width_mm", "depth_mm", "height_mm", "max_speed_mm_s")


class JobSerializer(serializers.ModelSerializer):
    item_id = serializers.PrimaryKeyRelatedField(source="item", queryset=PrintOrderItem.objects.all())
    printer_id = serializers.PrimaryKeyRelatedField(source="printer", queryset=Printer.objects.all())
    part_model_id = serializers.IntegerField(source="item.part_model_id", read_only=True)
    part_name = serializers.CharField(source="item.part_model.name", read_only=True)
    printer_name = serializers.CharField(source="printer.name", read_only=True)

    class Meta:
        model = PrintJob
        fields = (
            "id", "item_id", "part_model_id", "part_name",
            "printer_id", "printer_name", "printed_at", "printed_qty",
        )


class OrderItemInputSerializer(serializers.ModelSerializer):
    part_model_id = serializers.PrimaryKeyRelatedField(source="part_model", queryset=PartModel.objects.all())
    material_id = serializers.PrimaryKeyRelatedField(source="material", queryset=Material.objects.all())

    class Meta:
        model = PrintOrderItem
        fields = ("part_model_id", "material_id", "quantity")


class ItemSerializer(serializers.ModelSerializer):
    material_id = serializers.IntegerField(read_only=True)
    part_model = PartModelSummarySerializer(read_only=True)

    class Meta:
        model = PrintOrderItem
        fields = ("id", "material_id", "quantity", "part_model")


class OrderInputSerializer(serializers.Serializer):
    items = OrderItemInputSerializer(many=True, allow_empty=False)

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
