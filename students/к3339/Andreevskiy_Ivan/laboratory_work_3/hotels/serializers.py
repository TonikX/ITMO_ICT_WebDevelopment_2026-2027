from rest_framework import serializers

from .models import CleaningSchedule, Employee, Floor, Guest, Room, RoomType, Stay, StayGuest


class FloorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Floor
        fields = ["id", "number"]


class RoomTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = ["id", "name", "capacity", "daily_price"]


class GuestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Guest
        fields = ["id", "passport_number", "last_name", "first_name", "patronymic"]


class StaySummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Stay
        fields = ["id", "check_in", "check_out", "daily_rate"]


class RoomSerializer(serializers.ModelSerializer):
    floor_details = FloorSerializer(source="floor", read_only=True)
    type_details = RoomTypeSerializer(source="room_type", read_only=True)
    stays = StaySummarySerializer(many=True, read_only=True)

    class Meta:
        model = Room
        fields = ["id", "number", "floor", "room_type", "phone", "floor_details", "type_details", "stays"]


class OccupantInputSerializer(serializers.Serializer):
    guest = serializers.PrimaryKeyRelatedField(queryset=Guest.objects.all())
    origin_city = serializers.CharField(max_length=100)


class StayGuestSerializer(serializers.ModelSerializer):
    guest_details = GuestSerializer(source="guest", read_only=True)

    class Meta:
        model = StayGuest
        fields = ["id", "stay", "guest", "origin_city", "guest_details"]


class StaySerializer(serializers.ModelSerializer):
    guests = GuestSerializer(many=True, read_only=True)
    occupants = OccupantInputSerializer(many=True, write_only=True, required=False, allow_empty=False)
    memberships = StayGuestSerializer(many=True, read_only=True)
    daily_rate = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)

    class Meta:
        model = Stay
        fields = ["id", "room", "check_in", "check_out", "daily_rate", "guests", "occupants", "memberships"]

    def validate(self, attrs):
        if self.instance is None and not attrs.get("occupants"):
            raise serializers.ValidationError({"occupants": "Укажите хотя бы одного гостя."})
        members = attrs.get("occupants")
        if members is not None:
            ids = [m["guest"].pk for m in members]
            if len(ids) != len(set(ids)):
                raise serializers.ValidationError(
                    {"occupants": "Клиент не может повторяться в одном заселении."}
                )
        return attrs

    def create(self, validated_data):
        members = validated_data.pop("occupants")
        validated_data.setdefault("daily_rate", validated_data["room"].room_type.daily_price)
        stay = Stay.objects.create(**validated_data)
        for member in members:
            StayGuest.objects.create(stay=stay, **member)
        return stay

    def update(self, instance, validated_data):
        members = validated_data.pop("occupants", None)
        if members is not None:
            instance.memberships.all().delete()
            instance._prefetched_objects_cache = {}
        instance = super().update(instance, validated_data)
        if members is not None:
            for member in members:
                StayGuest.objects.create(stay=instance, **member)
        return instance


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ["id", "last_name", "first_name", "patronymic", "hired_on", "dismissed_on"]


class CleaningScheduleSerializer(serializers.ModelSerializer):
    employee_details = EmployeeSerializer(source="employee", read_only=True)

    class Meta:
        model = CleaningSchedule
        fields = ["id", "employee", "floor", "weekday", "valid_from", "valid_to", "employee_details"]


class DateActionSerializer(serializers.Serializer):
    date = serializers.DateField()


class ScheduleSlotSerializer(serializers.Serializer):
    weekday = serializers.IntegerField(min_value=1, max_value=7)
    floor = serializers.PrimaryKeyRelatedField(queryset=Floor.objects.all())


class ReplaceScheduleSerializer(serializers.Serializer):
    effective_from = serializers.DateField()
    slots = ScheduleSlotSerializer(many=True)

    def validate_slots(self, value):
        days = [slot["weekday"] for slot in value]
        if len(days) != len(set(days)):
            raise serializers.ValidationError("На один день недели назначается один этаж.")
        return value
