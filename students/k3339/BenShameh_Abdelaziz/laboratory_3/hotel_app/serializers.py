import datetime

from django.db.models import Q
from rest_framework import serializers

from .models import (CleaningSchedule, Employee, Floor, Guest, Room, RoomType,
                     Stay)
from .utils import period_q


class RoomTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = "__all__"


class FloorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Floor
        fields = "__all__"


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = "__all__"


class RoomDetailSerializer(serializers.ModelSerializer):
    room_type = RoomTypeSerializer(read_only=True)
    floor = FloorSerializer(read_only=True)

    class Meta:
        model = Room
        fields = "__all__"


class GuestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Guest
        fields = "__all__"


class StaySerializer(serializers.ModelSerializer):
    guests = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Guest.objects.all(), allow_empty=False
    )
    check_in = serializers.DateField(default=datetime.date.today)

    class Meta:
        model = Stay
        fields = ["id", "room", "guests", "check_in", "check_out"]

    def validate(self, attrs):
        inst = self.instance
        room = attrs.get("room", inst.room if inst else None)
        guests = attrs.get("guests", list(inst.guests.all()) if inst else [])
        check_in = attrs.get("check_in", inst.check_in if inst else None)
        check_out = attrs.get("check_out", inst.check_out if inst else None)

        if check_out and check_out < check_in:
            raise serializers.ValidationError(
                {"check_out": "Дата выселения не может быть раньше даты поселения."}
            )

        places = room.room_type.places
        if len(guests) > places:
            raise serializers.ValidationError(
                {"guests": f"В номере {room.room_number} мест: {places}, "
                           f"а клиентов указано: {len(guests)}."}
            )

        # Заселения пересекаются, если одно начинается раньше конца другого
        # и заканчивается позже начала другого. Выезд и заезд в один день разрешены.
        def overlapping():
            qs = Stay.objects.all()
            if inst:
                qs = qs.exclude(pk=inst.pk)
            qs = qs.filter(Q(check_out__isnull=True) | Q(check_out__gt=check_in))
            if check_out:
                qs = qs.filter(check_in__lt=check_out)
            return qs

        if overlapping().filter(room=room).exists():
            raise serializers.ValidationError(
                {"room": "В этот период номер уже занят."}
            )
        busy = overlapping().filter(guests__in=guests).values_list(
            "guests__last_name", flat=True).distinct()
        if busy:
            raise serializers.ValidationError(
                {"guests": "Уже проживают в этот период: " + ", ".join(set(busy))}
            )
        return attrs


class StayDetailSerializer(serializers.ModelSerializer):
    room = RoomDetailSerializer(read_only=True)
    guests = GuestSerializer(many=True, read_only=True)

    class Meta:
        model = Stay
        fields = ["id", "room", "guests", "check_in", "check_out"]


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = "__all__"
        read_only_fields = ["fired_at", "is_active"]


class CleaningScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = CleaningSchedule
        fields = "__all__"

    def validate_employee(self, employee):
        if not employee.is_active:
            raise serializers.ValidationError("Служащий уволен.")
        return employee


class CleaningScheduleDetailSerializer(serializers.ModelSerializer):
    floor = FloorSerializer(read_only=True)
    weekday_name = serializers.SerializerMethodField()

    class Meta:
        model = CleaningSchedule
        fields = ["id", "employee", "floor", "weekday", "weekday_name"]

    def get_weekday_name(self, obj):
        return ["понедельник", "вторник", "среда", "четверг", "пятница",
                "суббота", "воскресенье"][obj.weekday - 1]
