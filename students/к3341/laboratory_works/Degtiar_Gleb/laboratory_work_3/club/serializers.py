from rest_framework import serializers
from .models import Climber, Club, Mountain, Ascent, Participation


class ClimberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Climber
        fields = "__all__"


class ClubSerializer(serializers.ModelSerializer):
    climbers = ClimberSerializer(many=True, read_only=True)

    class Meta:
        model = Club
        fields = "__all__"


class MountainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mountain
        fields = "__all__"


class AscentSerializer(serializers.ModelSerializer):
    members = ClimberSerializer(many=True, read_only=True)

    class Meta:
        model = Ascent
        fields = "__all__"

    def validate(self, attrs):
        def value(key):
            return attrs.get(key, getattr(self.instance, key, None))

        for prefix in ("planned", "actual"):
            start, end = value(prefix + "_start"), value(prefix + "_end")
            if end and (not start or end <= start):
                raise serializers.ValidationError({prefix + "_end": "Окончание должно быть позже начала."})
        if value("planned_duration").total_seconds() <= 0:
            raise serializers.ValidationError({"planned_duration": "Требуется положительная длительность."})
        if value("success") is not None and not value("actual_end"):
            raise serializers.ValidationError({"success": "Сначала фиксируется завершение."})
        return attrs


class ParticipationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participation
        fields = "__all__"
