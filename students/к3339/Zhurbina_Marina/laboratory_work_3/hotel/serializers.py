from rest_framework import serializers

from .models import CleaningLog, CleaningSchedule, Client, Employee, Room, Stay


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = "__all__"


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = "__all__"


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = "__all__"


class CleaningScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = CleaningSchedule
        fields = "__all__"


class CleaningLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = CleaningLog
        fields = "__all__"


class StaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Stay
        fields = "__all__"

    def validate(self, data):
        instance = self.instance
        settlement = data.get("settlement_date", getattr(instance, "settlement_date", None))
        departure = data.get("departure_date", getattr(instance, "departure_date", None))
        room = data.get("room", getattr(instance, "room", None))

        if settlement and departure and departure < settlement:
            raise serializers.ValidationError(
                {"departure_date": "Дата выезда не может быть раньше даты поселения."}
            )

        if room is not None and departure is None:
            active = Stay.objects.filter(room=room, departure_date__isnull=True)
            if instance is not None:
                active = active.exclude(pk=instance.pk)
            occupied = active.count()
            if occupied >= room.capacity:
                raise serializers.ValidationError(
                    {"room": f"В номере {room.room_number} нет свободных мест: "
                             f"проживает {occupied} из {room.capacity}."}
                )
        return data


class StayForRoomSerializer(serializers.ModelSerializer):
    client = ClientSerializer(read_only=True)

    class Meta:
        model = Stay
        fields = ["id", "client", "settlement_date", "departure_date"]


class RoomDetailSerializer(serializers.ModelSerializer):
    stays = StayForRoomSerializer(many=True, read_only=True)
    clients = serializers.SerializerMethodField()

    class Meta:
        model = Room
        fields = [
            "id", "room_number", "capacity", "floor",
            "phone_number", "price_per_night", "stays", "clients",
        ]

    def get_clients(self, obj):
        clients = Client.objects.filter(stays__room=obj).distinct()
        return ClientSerializer(clients, many=True).data


class StayForClientSerializer(serializers.ModelSerializer):
    room = RoomSerializer(read_only=True)

    class Meta:
        model = Stay
        fields = ["id", "room", "settlement_date", "departure_date"]


class ClientDetailSerializer(serializers.ModelSerializer):
    stays = StayForClientSerializer(many=True, read_only=True)

    class Meta:
        model = Client
        fields = [
            "id", "passport_number", "last_name", "first_name",
            "middle_name", "city", "stays",
        ]


class CleaningScheduleNestedSerializer(serializers.ModelSerializer):
    employee = EmployeeSerializer(read_only=True)

    class Meta:
        model = CleaningSchedule
        fields = ["id", "employee", "weekday", "floor"]


class CleaningLogNestedSerializer(serializers.ModelSerializer):
    room = RoomSerializer(read_only=True)

    class Meta:
        model = CleaningLog
        fields = ["id", "room", "cleaning_date", "result"]


class EmployeeDetailSerializer(serializers.ModelSerializer):
    cleaning_schedule = CleaningScheduleNestedSerializer(many=True, read_only=True)
    cleaning_logs = CleaningLogNestedSerializer(many=True, read_only=True)

    class Meta:
        model = Employee
        fields = [
            "id", "last_name", "first_name", "middle_name",
            "hire_date", "fire_date",
            "cleaning_schedule", "cleaning_logs",
        ]
