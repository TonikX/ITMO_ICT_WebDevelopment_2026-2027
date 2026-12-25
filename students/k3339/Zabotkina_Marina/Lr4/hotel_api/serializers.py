from rest_framework import serializers
from .models import (
    City,
    CleaningSchedule,
    Client,
    Country,
    DocumentType,
    Employee,
    Employment,
    HotelFloor,
    Room,
    RoomType,
    Stay,
)


class CountrySerializer(serializers.ModelSerializer):

    class Meta:
        model = Country
        fields = "__all__"


class DocumentTypeSerializer(serializers.ModelSerializer):

    class Meta:
        model = DocumentType
        fields = "__all__"


class CitySerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source="country.country_name", read_only=True)

    class Meta:
        model = City
        fields = "__all__"


class RoomTypeSerializer(serializers.ModelSerializer):

    class Meta:
        model = RoomType
        fields = "__all__"


class HotelFloorSerializer(serializers.ModelSerializer):

    class Meta:
        model = HotelFloor
        fields = "__all__"


class RoomReadSerializer(serializers.ModelSerializer):
    floor_number = serializers.IntegerField(source="floor.floor_number", read_only=True)
    type_info = RoomTypeSerializer(source="type", read_only=True)
    is_free = serializers.BooleanField(read_only=True)

    class Meta:
        model = Room
        fields = [
            "room_id",
            "room_number",
            "phone_number",
            "floor",
            "floor_number",
            "type",
            "type_info",
            "is_free",
        ]


class RoomWriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Room
        fields = "__all__"


class ClientReadSerializer(serializers.ModelSerializer):
    doc_type_name = serializers.CharField(source="doc_type.type_name", read_only=True)
    citizenship_name = serializers.CharField(source="citizenship.country_name", read_only=True)
    city_name = serializers.CharField(source="city.city_name", read_only=True)

    class Meta:
        model = Client
        fields = "__all__"


class ClientWriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Client
        fields = "__all__"


class StayReadSerializer(serializers.ModelSerializer):
    client_info = ClientReadSerializer(source="client", read_only=True)
    room_info = RoomReadSerializer(source="room", read_only=True)
    total_days = serializers.IntegerField(read_only=True)
    total_cost = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Stay
        fields = "__all__"


class StayWriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Stay
        fields = "__all__"


class EmploymentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Employment
        fields = "__all__"


class EmployeeSerializer(serializers.ModelSerializer):
    is_employed = serializers.BooleanField(read_only=True)
    employments = EmploymentSerializer(many=True, read_only=True)

    class Meta:
        model = Employee
        fields = [
            "employee_id",
            "last_name",
            "first_name",
            "middle_name",
            "is_employed",
            "employments",
        ]


class CleaningScheduleReadSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()
    floor_number = serializers.IntegerField(source="floor.floor_number", read_only=True)
    day_name = serializers.CharField(source="get_day_of_week_display", read_only=True)

    class Meta:
        model = CleaningSchedule
        fields = [
            "schedule_id",
            "employee",
            "employee_name",
            "floor",
            "floor_number",
            "day_of_week",
            "day_name",
        ]

    def get_employee_name(self, obj):
        return f"{obj.employee.last_name} {obj.employee.first_name}"


class CleaningScheduleWriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = CleaningSchedule
        fields = "__all__"