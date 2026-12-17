from copy import copy

from django.core.exceptions import ValidationError
from djoser.serializers import UserSerializer
from rest_framework import serializers

from .models import Bus, BusType, Driver, DriverClass, PayRate, Route, ServiceAbsence, WorkSchedule


class CurrentUserSerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        fields = UserSerializer.Meta.fields + ("is_staff",)
        read_only_fields = UserSerializer.Meta.read_only_fields + ("is_staff",)


class FleetSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        # При PATCH проверяем полную запись с учётом уже сохранённых полей.
        record = copy(self.instance) if self.instance is not None else self.Meta.model()
        for field, value in attrs.items():
            setattr(record, field, value)
        try:
            record.full_clean()
        except ValidationError as error:
            raise serializers.ValidationError(error.message_dict)
        return attrs


class DriverClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverClass
        fields = "__all__"

    def validate_class_number(self, value):
        if self.instance and value != self.instance.pk:
            raise serializers.ValidationError("Номер существующего класса изменить нельзя.")
        return value


class PayRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayRate
        fields = "__all__"


class BusSerializer(FleetSerializer):
    capacity = serializers.IntegerField(source="bus_type.capacity", read_only=True)

    class Meta:
        model = Bus
        fields = "__all__"


class BusTypeSerializer(serializers.ModelSerializer):
    buses = BusSerializer(many=True, read_only=True)

    class Meta:
        model = BusType
        fields = "__all__"


class DriverSerializer(FleetSerializer):
    experience_years = serializers.IntegerField(read_only=True)
    salary = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True, allow_null=True)

    class Meta:
        model = Driver
        fields = "__all__"


class RouteSerializer(FleetSerializer):
    class Meta:
        model = Route
        fields = ["route_id", "route_number", "start_stop", "end_stop", "opens_at", "closes_at",
                  "interval_minutes", "duration_minutes"]


class RouteDetailSerializer(RouteSerializer):
    scheduled_buses = serializers.SerializerMethodField()

    class Meta(RouteSerializer.Meta):
        fields = RouteSerializer.Meta.fields + ["scheduled_buses"]

    def get_scheduled_buses(self, route):
        buses = route.scheduled_buses.select_related("bus_type").order_by("pk").distinct()
        return BusSerializer(buses, many=True).data


class WorkScheduleSerializer(FleetSerializer):
    class Meta:
        model = WorkSchedule
        fields = "__all__"
        # full_clean проверяет уникальность и для смен с пустыми фактическими назначениями.
        validators = []


class ServiceAbsenceSerializer(FleetSerializer):
    bus = serializers.IntegerField(source="schedule.planned_bus_id", read_only=True)
    date = serializers.DateField(source="schedule.date", read_only=True)
    reason_label = serializers.CharField(source="get_reason_display", read_only=True)

    class Meta:
        model = ServiceAbsence
        fields = "__all__"


class ReportDateSerializer(serializers.Serializer):
    date = serializers.DateField()
