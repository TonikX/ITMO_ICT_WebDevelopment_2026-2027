from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import serializers

from .models import CleaningShift, Employee, Floor, Guest, Room, Stay


class CurrentUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ("id", "username", "email", "first_name", "last_name", "is_staff")
        read_only_fields = ("id", "is_staff")


class FloorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Floor
        fields = ("id", "number")


class RoomSerializer(serializers.ModelSerializer):
    floor = serializers.SlugRelatedField(slug_field="number", queryset=Floor.objects.all())
    kind_label = serializers.CharField(source="get_kind_display", read_only=True)

    class Meta:
        model = Room
        fields = ("id", "number", "floor", "kind", "kind_label", "daily_rate", "phone")


class FloorDetailSerializer(FloorSerializer):
    rooms = RoomSerializer(many=True, read_only=True)

    class Meta(FloorSerializer.Meta):
        fields = (*FloorSerializer.Meta.fields, "rooms")


class GuestSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField(source="__str__")

    class Meta:
        model = Guest
        fields = ("id", "passport_number", "last_name", "first_name", "patronymic", "full_name", "city")


class GuestDetailSerializer(GuestSerializer):
    rooms = serializers.SerializerMethodField()

    class Meta(GuestSerializer.Meta):
        fields = (*GuestSerializer.Meta.fields, "rooms")

    def get_rooms(self, guest):
        rooms = guest.rooms.select_related("floor").distinct()
        return RoomSerializer(rooms, many=True).data


class EmployeeSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField(source="__str__")

    class Meta:
        model = Employee
        fields = ("id", "last_name", "first_name", "patronymic", "full_name", "active")


class ShiftSerializer(serializers.ModelSerializer):
    employee_name = serializers.ReadOnlyField(source="employee.__str__")
    weekday_label = serializers.CharField(source="get_weekday_display", read_only=True)
    floor = serializers.SlugRelatedField(slug_field="number", queryset=Floor.objects.all())

    class Meta:
        model = CleaningShift
        fields = ("id", "employee", "employee_name", "weekday", "weekday_label", "floor")

    def validate(self, values):
        employee = values.get("employee") or self.instance.employee
        if not employee.active:
            raise serializers.ValidationError({"employee": "Сотрудник уволен."})
        return values


class StaySerializer(serializers.ModelSerializer):
    guest_name = serializers.ReadOnlyField(source="guest.__str__")
    room_number = serializers.CharField(source="room.number", read_only=True)

    class Meta:
        model = Stay
        fields = ("id", "guest", "guest_name", "room", "room_number", "check_in", "check_out", "daily_rate")
        read_only_fields = ("check_out", "daily_rate")

    def validate_check_in(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Дата заселения не может быть позже сегодняшней.")
        return value


class CheckoutSerializer(serializers.Serializer):
    check_out = serializers.DateField(required=False)

    def validate_check_out(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Дата выселения не может быть позже сегодняшней.")
        return value


class PeriodSerializer(serializers.Serializer):
    start = serializers.DateField()
    end = serializers.DateField()

    def validate(self, data):
        if data["end"] <= data["start"]:
            raise serializers.ValidationError({"end": "Конец периода должен быть позже начала."})
        return data
