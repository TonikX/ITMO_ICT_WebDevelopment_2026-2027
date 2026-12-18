from collections import defaultdict
from django.db.models import Q
from rest_framework import serializers
from .models import (
    RoomType,
    Floor,
    Room,
    Client,
    Stay,
    Employee,
    CleaningSchedule
)

class RoomTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = (
            "id", "name", "capacity", "price_per_day"
        )

    def validate_capacity(self, value):
        if not 1 <= value <= 3:
            raise serializers.ValidationError(
                "Вместимость номера должна быть от 1 до 3."
            )
        return value

    def validate_price_per_day(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Стоимость проживания должна быть положительной."
            )
        return value

class FloorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Floor
        fields = ("id", "number")

class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = (
            "id", "number", "floor", "room_type", "phone"
        )

class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = (
            "id",
            "passport_number",
            "last_name",
            "first_name",
            "patronymic",
            "city"
        )

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = (
            "id",
            "last_name",
            "first_name",
            "patronymic",
            "hire_date",
            "dismissal_date"
        )

    def validate(self, attrs):
        hire_date = attrs.get(
            "hire_date",
            getattr(self.instance, "hire_date", None)
        )

        dismissal_date = attrs.get(
            "dismissal_date",
            getattr(self.instance, "dismissal_date", None)
        )

        if dismissal_date is not None and dismissal_date < hire_date:
            raise serializers.ValidationError({
                "dismissal_date":
                    "Дата увольнения не может быть раньше даты приёма."
            })

        return attrs
    
class StaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Stay
        fields = (
            "id",
            "client",
            "room",
            "check_in",
            "check_out"
        )

    def validate(self, attrs):
        client = attrs.get(
            "client", getattr(self.instance, "client", None)
        )
        room = attrs.get(
            "room", getattr(self.instance, "room", None)
        )
        check_in = attrs.get(
            "check_in", getattr(self.instance, "check_in", None)
        )
        check_out = attrs.get(
            "check_out", getattr(self.instance, "check_out", None)
        )

        if check_out is not None and check_out <= check_in:
            raise serializers.ValidationError({
                "check_out":
                    "Дата выселения должна быть позже даты заселения."
            })

        overlapping = Stay.objects.filter(
            Q(check_out__isnull=True)
            | Q(check_out__gt=check_in)
        )

        if check_out is not None:
            overlapping = overlapping.filter(
                check_in__lt=check_out
            )

        if self.instance is not None:
            overlapping = overlapping.exclude(
                pk=self.instance.pk
            )

        if overlapping.filter(client=client).exists():
            raise serializers.ValidationError({
                "client":
                    "Клиент уже проживает в гостинице в указанный период."
            })

        events = defaultdict(int)

        events[check_in] += 1

        if check_out is not None:
            events[check_out] -= 1

        for stay in overlapping.filter(room=room):
            start = max(stay.check_in, check_in)

            events[start] += 1

            end = stay.check_out
            
            if check_out is not None:
                end = min(end, check_out) if end is not None else check_out
                
            if end is not None:
                events[end] -= 1
                
        occupied = 0

        for event_date in sorted(events):
            occupied += events[event_date]

            if occupied > room.room_type.capacity:
                raise serializers.ValidationError({
                    "room":
                        "Превышена допустимая вместимость номера."
                })

        return attrs
    
class CleaningScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = CleaningSchedule
        fields = (
            "id",
            "employee",
            "floor",
            "weekday",
            "valid_from",
            "valid_to"
        )

    def validate(self, attrs):
        employee = attrs.get(
            "employee",
            getattr(self.instance, "employee", None)
        )

        floor = attrs.get(
            "floor",
            getattr(self.instance, "floor", None)
        )

        weekday = attrs.get(
            "weekday",
            getattr(self.instance, "weekday", None)
        )

        valid_from = attrs.get(
            "valid_from",
            getattr(self.instance, "valid_from", None)
        )

        valid_to = attrs.get(
            "valid_to",
            getattr(self.instance, "valid_to", None)
        )

        if valid_to is not None and valid_to < valid_from:
            raise serializers.ValidationError({
                "valid_to":
                    "Дата окончания графика не может быть раньше даты начала."
            })

        if valid_from < employee.hire_date:
            raise serializers.ValidationError({
                "valid_from":
                    "График не может начинаться до приёма на работу."
            })

        if employee.dismissal_date is not None:
            if valid_from > employee.dismissal_date:
                raise serializers.ValidationError({
                    "valid_from":
                        "Сотрудник уже уволен."
                })

            if valid_to is None or valid_to > employee.dismissal_date:
                raise serializers.ValidationError({
                    "valid_to":
                        "График не может действовать после увольнения."
                })

        overlapping = CleaningSchedule.objects.filter(
            Q(valid_to__isnull=True)
            | Q(valid_to__gte=valid_from),
            employee=employee,
            weekday=weekday
        ).exclude(floor=floor)

        if valid_to is not None:
            overlapping = overlapping.filter(
                valid_from__lte=valid_to
            )

        if self.instance is not None:
            overlapping = overlapping.exclude(
                pk=self.instance.pk
            )

        for schedule in overlapping:
            start = max(valid_from, schedule.valid_from)

            end_dates = [
                d for d in (valid_to, schedule.valid_to)
                if d is not None
            ]

            end = min(end_dates) if end_dates else None

            days_until_weekday = (
                weekday - start.isoweekday()
            ) % 7

            if end is None or days_until_weekday <= (end - start).days:
                raise serializers.ValidationError({
                    "floor":
                        "Сотрудник уже назначен на другой этаж в этот день."
                })

        return attrs
    
class FloorDetailSerializer(FloorSerializer):
    rooms = RoomSerializer(many=True, read_only=True)

    class Meta(FloorSerializer.Meta):
        fields = FloorSerializer.Meta.fields + ("rooms",)


class ClientDetailSerializer(ClientSerializer):
    rooms = serializers.SerializerMethodField()

    class Meta(ClientSerializer.Meta):
        fields = ClientSerializer.Meta.fields + ("rooms",)

    def get_rooms(self, obj):
        rooms = obj.rooms.all().distinct().order_by("number")

        return RoomSerializer(
            rooms,
            many=True,
            context=self.context
        ).data