from djoser.serializers import UserCreateSerializer, UserSerializer
from rest_framework import serializers

from .models import Material, PartModel, Printer, PrintJob, PrintOrder, PrintOrderItem, UserProfile
from .permissions import is_operator


class UserRegisterSerializer(UserCreateSerializer):
    class Meta(UserCreateSerializer.Meta):
        fields = ("id", "username", "email", "first_name", "last_name", "password")


class CurrentUserSerializer(UserSerializer):
    is_operator = serializers.SerializerMethodField()
    date_joined = serializers.DateTimeField(read_only=True)
    phone = serializers.CharField(max_length=32, required=False, allow_blank=True, write_only=True)
    telegram = serializers.CharField(max_length=64, required=False, allow_blank=True, write_only=True)
    bio = serializers.CharField(max_length=500, required=False, allow_blank=True, write_only=True)
    avatar_url = serializers.URLField(max_length=300, required=False, allow_blank=True, write_only=True)

    class Meta(UserSerializer.Meta):
        fields = (
            "id", "username", "email", "first_name", "last_name",
            "date_joined", "is_operator", "phone", "telegram", "bio", "avatar_url",
        )
        read_only_fields = ("id", "username", "date_joined", "is_operator")

    def get_is_operator(self, obj):
        return is_operator(obj)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        profile = UserProfile.objects.filter(user=instance).first()
        data["phone"] = profile.phone if profile else ""
        data["telegram"] = profile.telegram if profile else ""
        data["bio"] = profile.bio if profile else ""
        data["avatar_url"] = profile.avatar_url if profile else ""
        return data

    def update(self, instance, validated_data):
        profile_fields = ("phone", "telegram", "bio", "avatar_url")
        profile_data = {}
        for field in profile_fields:
            if field in validated_data:
                profile_data[field] = validated_data.pop(field)
        instance = super().update(instance, validated_data)
        if profile_data:
            profile, _ = UserProfile.objects.get_or_create(user=instance)
            for field, value in profile_data.items():
                setattr(profile, field, value)
            profile.save()
        return instance


class MaterialSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ("id", "name")


class MaterialSerializer(MaterialSummarySerializer):
    used_in_orders = serializers.SerializerMethodField()

    class Meta(MaterialSummarySerializer.Meta):
        fields = ("id", "name", "used_in_orders")

    def get_used_in_orders(self, obj):
        return obj.order_items.exists()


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
    used_in_orders = serializers.SerializerMethodField()

    class Meta(PartModelSummarySerializer.Meta):
        fields = ("id", "owner_id", "owner_username") + PartModelSummarySerializer.Meta.fields[1:] + ("used_in_orders",)

    def get_used_in_orders(self, obj):
        return obj.order_items.exists()

    def validate(self, attrs):
        if {"owner", "owner_id"}.intersection(self.initial_data):
            raise serializers.ValidationError("Владельца 3D-модели назначает система.")
        return attrs


class ActivePrinterJobSerializer(serializers.ModelSerializer):
    order_id = serializers.IntegerField(source="item.order_id", read_only=True)
    item_id = serializers.IntegerField(read_only=True)
    part_name = serializers.CharField(source="item.part_model.name", read_only=True)
    material_name = serializers.CharField(source="item.material.name", read_only=True)
    operator_id = serializers.IntegerField(source="item.order.operator_id", read_only=True)
    operator_username = serializers.CharField(source="item.order.operator.username", read_only=True, allow_null=True)

    class Meta:
        model = PrintJob
        fields = (
            "id", "order_id", "item_id", "part_name", "material_name",
            "planned_qty", "estimated_duration_min", "started_at",
            "operator_id", "operator_username",
        )


class PrinterSerializer(serializers.ModelSerializer):
    is_busy = serializers.SerializerMethodField()
    active_job = serializers.SerializerMethodField()
    jobs_count = serializers.SerializerMethodField()

    class Meta:
        model = Printer
        fields = (
            "id", "name", "width_mm", "depth_mm", "height_mm", "max_speed_mm_s",
            "is_busy", "active_job", "jobs_count",
        )

    def get_active_job(self, obj):
        job = obj.jobs.filter(status=PrintJob.Status.PRINTING).select_related(
            "item", "item__part_model", "item__material", "item__order", "item__order__operator",
        ).first()
        return ActivePrinterJobSerializer(job).data if job else None

    def get_is_busy(self, obj):
        return obj.jobs.filter(status=PrintJob.Status.PRINTING).exists()

    def get_jobs_count(self, obj):
        return obj.jobs.count()


class JobSerializer(serializers.ModelSerializer):
    item_id = serializers.IntegerField(read_only=True)
    part_model_id = serializers.IntegerField(source="item.part_model_id", read_only=True)
    part_name = serializers.CharField(source="item.part_model.name", read_only=True)
    printer_id = serializers.IntegerField(read_only=True)
    printer_name = serializers.CharField(source="printer.name", read_only=True)
    actual_duration_min = serializers.SerializerMethodField()

    class Meta:
        model = PrintJob
        fields = (
            "id", "item_id", "part_model_id", "part_name",
            "printer_id", "printer_name", "status",
            "planned_qty", "printed_qty", "estimated_duration_min",
            "started_at", "finished_at", "actual_duration_min",
        )

    def get_actual_duration_min(self, obj):
        if obj.finished_at is None:
            return None
        return round((obj.finished_at - obj.started_at).total_seconds() / 60, 1)


class StartJobInputSerializer(serializers.Serializer):
    item_id = serializers.PrimaryKeyRelatedField(source="item", queryset=PrintOrderItem.objects.all())
    printer_id = serializers.PrimaryKeyRelatedField(source="printer", queryset=Printer.objects.all())
    planned_qty = serializers.IntegerField(min_value=1)
    estimated_duration_min = serializers.IntegerField(min_value=1)


class FinishJobInputSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[PrintJob.Status.COMPLETED, PrintJob.Status.CANCELLED],
        default=PrintJob.Status.COMPLETED,
    )
    printed_qty = serializers.IntegerField(min_value=0)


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
    in_progress_qty = serializers.IntegerField(read_only=True)

    class Meta(ItemSerializer.Meta):
        fields = ItemSerializer.Meta.fields + ("material_name", "printed_qty", "in_progress_qty")


class OrderDetailItemSerializer(OrderItemSerializer):
    jobs = JobSerializer(many=True, read_only=True)

    class Meta(OrderItemSerializer.Meta):
        fields = OrderItemSerializer.Meta.fields + ("jobs",)


class OrderSerializer(serializers.ModelSerializer):
    client_username = serializers.CharField(source="client.username")
    client_full_name = serializers.SerializerMethodField()
    operator_username = serializers.CharField(source="operator.username", allow_null=True)
    operator_full_name = serializers.SerializerMethodField()
    active_jobs_count = serializers.IntegerField(read_only=True)
    items = OrderItemSerializer(many=True)

    class Meta:
        model = PrintOrder
        fields = (
            "id", "client_id", "client_username", "client_full_name",
            "operator_id", "operator_username", "operator_full_name",
            "status", "created_at", "completed_at", "active_jobs_count", "items",
        )

    def get_client_full_name(self, obj):
        return obj.client.get_full_name().strip() or obj.client.username

    def get_operator_full_name(self, obj):
        if obj.operator is None:
            return None
        return obj.operator.get_full_name().strip() or obj.operator.username


class OrderDetailSerializer(OrderSerializer):
    items = OrderDetailItemSerializer(many=True)
