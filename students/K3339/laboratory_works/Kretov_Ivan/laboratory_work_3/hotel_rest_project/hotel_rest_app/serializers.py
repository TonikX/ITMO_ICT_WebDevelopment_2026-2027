from django.core.exceptions import ValidationError
from rest_framework import serializers
from .models import *


class GuestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Guest
        fields = "__all__"
        extra_kwargs = {"passport": {"trim_whitespace": False}}


class StayDatesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stay
        fields = ("id", "check_in_date", "check_out_date")


class GuestSearchSerializer(GuestSerializer):
    stays = StayDatesSerializer(many=True, read_only=True)


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = "__all__"


class FloorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Floor
        fields = "__all__"


class RoomTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = "__all__"


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = "__all__"

class RoomFullSerializer(serializers.ModelSerializer):
    floor_id = FloorSerializer()
    type_id = RoomTypeSerializer()

    class Meta:
        model = Room
        fields = "__all__"


class StaySerializer(serializers.ModelSerializer):
    def save(self, **kwargs):
        try:
            return super().save(**kwargs)
        except ValidationError as error:
            raise serializers.ValidationError(error.messages) from error

    class Meta:
        model = Stay
        fields = "__all__"
        read_only_fields = ("charge_per_day",)

class StayFullSerializer(serializers.ModelSerializer):
    guest_id = GuestSerializer()
    room_id = RoomFullSerializer()

    class Meta:
        model = Stay
        fields = "__all__"


class ChargeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Charge
        fields = "__all__"

class ChargeFullSerializer(serializers.ModelSerializer):
    stay_id = StayFullSerializer()

    class Meta:
        model = Charge
        fields = "__all__"


class CleaningScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = CleaningSchedule
        fields = "__all__"

class CleaningScheduleFullSerializer(serializers.ModelSerializer):
    employee_id = EmployeeSerializer()
    floor_id = FloorSerializer()

    class Meta:
        model = CleaningSchedule
        fields = "__all__"


class CleaningLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = CleaningLog
        fields = "__all__"

class CleaningLogFullSerializer(serializers.ModelSerializer):
    employee_id = EmployeeSerializer()
    schedule_id = CleaningScheduleFullSerializer()
    room_id = RoomFullSerializer()

    class Meta:
        model = CleaningLog
        fields = "__all__"



class GuestCountByCitySerializer(serializers.Serializer):
    city  = serializers.CharField()
    count = serializers.IntegerField()