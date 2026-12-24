from django.contrib.auth.models import User
from django.utils import timezone
from djoser.serializers import UserCreateSerializer
from rest_framework import serializers

from .models import Ascent, Climber, Club, Mountain, Participation, Section


class RegistrationSerializer(UserCreateSerializer):
    email = serializers.EmailField(max_length=254)


class ProfileSerializer(serializers.ModelSerializer):
    climber = serializers.PrimaryKeyRelatedField(read_only=True, default=None)
    full_name = serializers.CharField(source="climber.full_name", read_only=True, default=None)
    email = serializers.EmailField(max_length=254)

    class Meta:
        model = User
        fields = ["id", "username", "email", "is_staff", "climber", "full_name"]
        read_only_fields = ["username", "is_staff"]


class ClubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = ["id", "name", "city", "country", "contact_person", "email", "phone"]


class SectionSerializer(serializers.ModelSerializer):
    club_name = serializers.CharField(source="club.name", read_only=True)

    class Meta:
        model = Section
        fields = ["id", "club", "club_name", "name"]


class ClimberSerializer(serializers.ModelSerializer):
    club_name = serializers.CharField(source="club.name", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True, default=None)

    class Meta:
        model = Climber
        fields = [
            "id",
            "full_name",
            "address",
            "phone",
            "club",
            "club_name",
            "user",
            "username",
        ]


class ParticipantSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="climber.full_name")

    class Meta:
        model = Participation
        fields = [
            "climber",
            "full_name",
            "is_leader",
            "individual_success",
            "incident_type",
            "incident_description",
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if not self.context["request"].user.is_staff:
            data.pop("incident_type")
            data.pop("incident_description")
        return data


class AscentSerializer(serializers.ModelSerializer):
    participants = ParticipantSerializer(many=True, read_only=True)
    climbers = serializers.PrimaryKeyRelatedField(
        queryset=Climber.objects.all(), many=True, write_only=True, allow_empty=False
    )
    mountain_name = serializers.CharField(source="mountain.name", read_only=True)
    section_name = serializers.CharField(source="section.name", read_only=True)

    class Meta:
        model = Ascent
        fields = [
            "id",
            "mountain",
            "mountain_name",
            "section",
            "section_name",
            "route_description",
            "status",
            "planned_start",
            "planned_end",
            "planned_minutes",
            "actual_start",
            "actual_end",
            "actual_minutes",
            "group_success",
            "group_note",
            "participants",
            "climbers",
        ]
        read_only_fields = [
            "status",
            "actual_start",
            "actual_end",
            "group_success",
            "group_note",
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if not self.context["request"].user.is_staff:
            data.pop("group_note")
        return data

    def validate(self, attrs):
        if set(self.initial_data).intersection(self.Meta.read_only_fields):
            raise serializers.ValidationError(
                "Для изменения статуса используйте действие старта, отмены или завершения."
            )
        start = attrs.get("planned_start", getattr(self.instance, "planned_start", None))
        end = attrs.get("planned_end", getattr(self.instance, "planned_end", None))
        if end <= start:
            raise serializers.ValidationError(
                {"planned_end": "Возвращение должно быть позже старта."}
            )
        members = attrs.get("climbers", [])
        if len(set(members)) != len(members):
            raise serializers.ValidationError({"climbers": "Участник указан дважды."})
        return attrs


class MountainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mountain
        fields = ["id", "name", "height_m", "country", "region"]


class MountainDetailSerializer(MountainSerializer):
    ascents = AscentSerializer(many=True, read_only=True)

    class Meta(MountainSerializer.Meta):
        fields = MountainSerializer.Meta.fields + ["ascents"]


class StartSerializer(serializers.Serializer):
    actual_start = serializers.DateTimeField()
    leader = serializers.IntegerField(max_value=9223372036854775807, min_value=1)

    def validate_actual_start(self, value):
        if value > timezone.now():
            raise serializers.ValidationError("Время старта еще не наступило.")
        return value


class ResultSerializer(serializers.Serializer):
    climber = serializers.IntegerField(max_value=9223372036854775807, min_value=1)
    individual_success = serializers.BooleanField()
    incident_type = serializers.CharField(
        max_length=20, required=False, allow_null=True, allow_blank=True
    )
    incident_description = serializers.CharField(
        required=False, allow_null=True, allow_blank=True
    )

    def validate(self, attrs):
        if bool(attrs.get("incident_type")) != bool(attrs.get("incident_description")):
            raise serializers.ValidationError("Укажите вид и описание происшествия.")
        return attrs


class FinishSerializer(serializers.Serializer):
    actual_end = serializers.DateTimeField()
    group_success = serializers.BooleanField()
    group_note = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    participants = ResultSerializer(many=True, allow_empty=False)

    def validate(self, attrs):
        ascent = self.instance
        if not ascent.actual_start < attrs["actual_end"] <= timezone.now():
            raise serializers.ValidationError(
                {"actual_end": "Укажите время после старта и не позже текущего момента."}
            )
        results = attrs["participants"]
        members = sorted(row["climber"] for row in results)
        if members != sorted(ascent.participants.values_list("climber_id", flat=True)):
            raise serializers.ValidationError(
                {"participants": "Укажите результат каждого участника ровно один раз."}
            )
        if any(row.get("incident_type") for row in results) and not attrs.get("group_note"):
            raise serializers.ValidationError(
                {"group_note": "Добавьте общее пояснение к происшествию."}
            )
        return attrs
