from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from .models import Ascent, AscentParticipant, Climber, Club, Mountain


class ClubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = "__all__"


class ClimberSerializer(serializers.ModelSerializer):
    club_name = serializers.CharField(source="club.name", read_only=True, default=None)

    class Meta:
        model = Climber
        fields = ["id", "club", "club_name", "full_name", "address"]


class MountainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mountain
        fields = "__all__"


class AscentParticipantSerializer(serializers.ModelSerializer):
    climber_name = serializers.CharField(source="climber.full_name", read_only=True)

    class Meta:
        model = AscentParticipant
        fields = [
            "id", "ascent", "climber", "climber_name", "is_successful",
            "incident_type", "incident_details",
        ]
        validators = [UniqueTogetherValidator(
            queryset=AscentParticipant.objects.all(), fields=["ascent", "climber"],
            message="Альпинист уже включён в эту группу.",
        )]


class AscentSerializer(serializers.ModelSerializer):
    mountain_name = serializers.CharField(source="mountain.name", read_only=True)
    participants = AscentParticipantSerializer(many=True, read_only=True)
    climbers = ClimberSerializer(many=True, read_only=True)
    planned_duration_hours = serializers.SerializerMethodField()
    actual_duration_hours = serializers.SerializerMethodField()

    class Meta:
        model = Ascent
        fields = [
            "id", "mountain", "mountain_name", "route_description",
            "planned_start_at", "planned_end_at", "actual_start_at", "actual_end_at",
            "group_success", "group_notes", "participants", "climbers",
            "planned_duration_hours", "actual_duration_hours",
        ]

    def get_planned_duration_hours(self, obj):
        return (obj.planned_end_at - obj.planned_start_at).total_seconds() / 3600

    def get_actual_duration_hours(self, obj):
        if obj.actual_start_at is None or obj.actual_end_at is None:
            return None
        return (obj.actual_end_at - obj.actual_start_at).total_seconds() / 3600

    def validate(self, attrs):
        # При PATCH отсутствующие поля берём из существующей записи.
        planned_start = attrs.get("planned_start_at", getattr(self.instance, "planned_start_at", None))
        planned_end = attrs.get("planned_end_at", getattr(self.instance, "planned_end_at", None))
        actual_start = attrs.get("actual_start_at", getattr(self.instance, "actual_start_at", None))
        actual_end = attrs.get("actual_end_at", getattr(self.instance, "actual_end_at", None))

        if planned_start and planned_end and planned_end <= planned_start:
            raise serializers.ValidationError({"planned_end_at": "Окончание должно быть позже начала."})
        if actual_end and not actual_start:
            raise serializers.ValidationError({"actual_start_at": "Укажите фактическое начало."})
        if actual_start and actual_end and actual_end < actual_start:
            raise serializers.ValidationError({"actual_end_at": "Окончание не может быть раньше начала."})
        return attrs


class PeriodSerializer(serializers.Serializer):
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    def validate(self, attrs):
        if attrs["date_to"] < attrs["date_from"]:
            raise serializers.ValidationError("date_to не может быть раньше date_from.")
        return attrs


class MountainCountSerializer(MountainSerializer):
    climbers_count = serializers.IntegerField(read_only=True)

    class Meta(MountainSerializer.Meta):
        fields = ["id", "name", "elevation_m", "country", "region", "climbers_count"]


class ClimberMountainCountSerializer(serializers.Serializer):
    climber_id = serializers.IntegerField()
    climber_name = serializers.CharField()
    mountain_id = serializers.IntegerField()
    mountain_name = serializers.CharField()
    ascents_count = serializers.IntegerField()
