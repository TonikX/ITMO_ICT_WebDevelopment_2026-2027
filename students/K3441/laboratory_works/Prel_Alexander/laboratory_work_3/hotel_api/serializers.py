from rest_framework import serializers
from .models import Floor, RoomType, Room, Client, Stay, Employee, CleaningSchedule


class RoomTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = ["id", "title", "capacity", "daily_rate"]


class RoomSerializer(serializers.ModelSerializer):
    room_type = RoomTypeSerializer(read_only=True)
    room_type_id = serializers.PrimaryKeyRelatedField(
        queryset=RoomType.objects.all(), source="room_type", write_only=True
    )
    floor_number = serializers.IntegerField(source="floor.number", read_only=True)

    class Meta:
        model = Room
        fields = ["id", "number", "phone", "floor", "floor_number", "room_type", "room_type_id"]


class FloorSerializer(serializers.ModelSerializer):
    rooms = RoomSerializer(many=True, read_only=True)

    class Meta:
        model = Floor
        fields = ["id", "number", "description", "rooms"]


class StaySerializer(serializers.ModelSerializer):
    room_number = serializers.CharField(source="room.number", read_only=True)
    client_name = serializers.CharField(source="client", read_only=True)

    class Meta:
        model = Stay
        fields = [
            "id",
            "client",
            "client_name",
            "room",
            "room_number",
            "check_in",
            "check_out",
            "daily_rate",
        ]
        read_only_fields = ["daily_rate"]


class ClientSerializer(serializers.ModelSerializer):
    stays = StaySerializer(many=True, read_only=True)
    rooms = serializers.SerializerMethodField()

    def get_rooms(self, obj):
        # M:N явно показана без повторения комнаты при повторных посещениях.
        rooms = {
            stay.room_id: {"id": stay.room_id, "number": stay.room.number}
            for stay in obj.stays.all()
        }
        return list(rooms.values())

    class Meta:
        model = Client
        fields = [
            "id",
            "passport_number",
            "last_name",
            "first_name",
            "patronymic",
            "city",
            "home_address",
            "stays",
            "rooms",
        ]


class ScheduleSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee", read_only=True)
    floor_number = serializers.IntegerField(source="floor.number", read_only=True)
    weekday_name = serializers.CharField(source="get_weekday_display", read_only=True)

    class Meta:
        model = CleaningSchedule
        fields = [
            "id",
            "employee",
            "employee_name",
            "floor",
            "floor_number",
            "weekday",
            "weekday_name",
            "effective_from",
            "effective_to",
        ]


class EmployeeSerializer(serializers.ModelSerializer):
    schedules = ScheduleSerializer(many=True, read_only=True)

    class Meta:
        model = Employee
        fields = [
            "id",
            "last_name",
            "first_name",
            "patronymic",
            "hired_on",
            "dismissed_on",
            "schedules",
        ]
        read_only_fields = ["dismissed_on"]


class PeriodQuery(serializers.Serializer):
    start = serializers.DateField()
    end = serializers.DateField()

    def validate(self, attrs):
        if attrs["end"] < attrs["start"]:
            raise serializers.ValidationError("Конец периода раньше начала.")
        return attrs


class RoomPeriodQuery(PeriodQuery):
    room = serializers.PrimaryKeyRelatedField(queryset=Room.objects.all())


class ClientPeriodQuery(PeriodQuery):
    client = serializers.PrimaryKeyRelatedField(queryset=Client.objects.all())


class CleanerQuery(serializers.Serializer):
    client = serializers.PrimaryKeyRelatedField(queryset=Client.objects.all())
    weekday = serializers.IntegerField(min_value=0, max_value=6)
    on_date = serializers.DateField(required=False)


class QuarterQuery(serializers.Serializer):
    quarter = serializers.IntegerField(min_value=1, max_value=4)


class CityQuery(serializers.Serializer):
    city = serializers.CharField(max_length=100)


class DismissInput(serializers.Serializer):
    dismissed_on = serializers.DateField()


class RescheduleInput(serializers.Serializer):
    effective_from = serializers.DateField()
    floor = serializers.PrimaryKeyRelatedField(queryset=Floor.objects.all())
    weekday = serializers.IntegerField(min_value=0, max_value=6, required=False)


class CheckoutInput(serializers.Serializer):
    check_out = serializers.DateTimeField(required=False)


def validated(serializer_class, data):
    serializer = serializer_class(data=data)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data
