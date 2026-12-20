from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from rooms.models import Booking, Building, Feature, Room
from rooms.workflow import SLOT_CONFLICT, save_request


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ["id", "username", "first_name", "last_name", "email", "is_staff"]
        read_only_fields = ["username", "is_staff"]


class FeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feature
        fields = ["id", "name"]


class CompactRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ["id", "code", "name", "capacity"]


class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = ["id", "name", "address"]


class BuildingDetailSerializer(BuildingSerializer):
    rooms = CompactRoomSerializer(many=True, read_only=True)

    class Meta(BuildingSerializer.Meta):
        fields = [*BuildingSerializer.Meta.fields, "rooms"]


class RoomSerializer(serializers.ModelSerializer):
    building = BuildingSerializer(read_only=True)
    building_id = serializers.PrimaryKeyRelatedField(source="building", queryset=Building.objects.all(), write_only=True)
    features = FeatureSerializer(many=True, read_only=True)
    feature_ids = serializers.PrimaryKeyRelatedField(
        source="features", queryset=Feature.objects.all(), many=True, required=False, write_only=True,
    )

    class Meta:
        model = Room
        fields = ["id", "building", "building_id", "code", "name", "capacity", "description", "features", "feature_ids"]
        validators = [
            UniqueTogetherValidator(queryset=Room.objects.all(), fields=["building_id", "code"]),
        ]


class BookingSerializer(serializers.ModelSerializer):
    room = RoomSerializer(read_only=True)
    room_id = serializers.PrimaryKeyRelatedField(source="room", queryset=Room.objects.all(), write_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    slot_label = serializers.CharField(source="get_slot_display", read_only=True)

    class Meta:
        model = Booking
        fields = ["id", "room", "room_id", "day", "slot", "purpose", "status", "status_label", "slot_label", "created_at"]
        read_only_fields = ["status", "created_at"]
        # The same database-backed conflict check serves the Jinja forms and the API.
        validators = []

    def validate(self, attrs):
        day = attrs.get("day", self.instance.day if self.instance else None)
        if day is not None:
            try:
                Booking.validate_day(day)
            except ValidationError as exc:
                raise serializers.ValidationError({"day": exc.messages}) from exc
        return attrs

    def create(self, validated_data):
        return self.save_checked(Booking(**validated_data))

    def update(self, instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
        return self.save_checked(instance)

    @staticmethod
    def save_checked(booking):
        if not save_request(booking):
            raise serializers.ValidationError({"slot": [SLOT_CONFLICT]})
        return booking


class StaffBookingSerializer(BookingSerializer):
    applicant = serializers.CharField(source="owner.username", read_only=True)

    class Meta(BookingSerializer.Meta):
        fields = [*BookingSerializer.Meta.fields, "applicant"]


class DecisionSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[Booking.Status.APPROVED, Booking.Status.REJECTED])
