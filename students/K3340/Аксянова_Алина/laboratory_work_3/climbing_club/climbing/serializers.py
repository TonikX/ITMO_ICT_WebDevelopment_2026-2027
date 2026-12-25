from rest_framework import serializers

from .models import Climber, Club, Membership, Mountain, Route, RoutePoint, Team, Ascent, Incident
from django.contrib.auth.models import User

class MountainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mountain
        fields = ["id", "name", "country", "region", "height_m"]


class RoutePointSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoutePoint
        fields = ["id", "route", "position", "name", "latitude", "longitude"]


class RouteSerializer(serializers.ModelSerializer):
    points = RoutePointSerializer(many=True, read_only=True)

    class Meta:
        model = Route
        fields = ["id", "mountain", "name", "description", "points"]

class ClubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = ["id", "name", "country", "city", "contact_name", "email", "phone"]


class ClimberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Climber
        fields = ["id", "club", "full_name", "address"]


class MembershipSerializer(serializers.ModelSerializer):
    climber_name = serializers.CharField(source="climber.full_name", read_only=True)

    class Meta:
        model = Membership
        fields = ["id", "team", "climber", "climber_name", "outcome"]

class TeamSerializer(serializers.ModelSerializer):
    memberships = MembershipSerializer(many=True, read_only=True)

    class Meta:
        model = Team
        fields = ["id", "name", "organizer", "memberships"]

class AscentSerializer(serializers.ModelSerializer):
    planned_duration = serializers.DurationField(read_only=True)

    class Meta:
        model = Ascent
        fields = [
            "id", "route", "team", "planned_start", "planned_end",
            "planned_duration", "actual_start", "actual_end", "outcome",
            "group_notes", "created_by", "created_at", "updated_at",
        ]
        read_only_fields = [
            "actual_start", "actual_end", "outcome", "group_notes",
            "created_by", "created_at", "updated_at",
        ]

    def validate(self, attrs):
        start = attrs.get("planned_start", getattr(self.instance, "planned_start", None))
        end = attrs.get("planned_end", getattr(self.instance, "planned_end", None))

        if start and end and end <= start:
            raise serializers.ValidationError({
                "planned_end": "Окончание должно быть позже начала."
            })
        return attrs

class AscentStartSerializer(serializers.Serializer):
    actual_start = serializers.DateTimeField()
    started_memberships = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        allow_empty=False,
    )

class ParticipantResultSerializer(serializers.Serializer):
    membership = serializers.IntegerField(min_value=1)
    outcome = serializers.ChoiceField(
        choices=[Membership.Outcome.SUMMITED, Membership.Outcome.UNSUCCESSFUL]
    )


class IncidentInputSerializer(serializers.Serializer):
    membership = serializers.IntegerField(min_value=1)
    kind = serializers.ChoiceField(choices=Incident.Kind.choices)
    occurred_at = serializers.DateTimeField()
    details = serializers.CharField()


class AscentFinishSerializer(serializers.Serializer):
    actual_end = serializers.DateTimeField()
    results = ParticipantResultSerializer(many=True, allow_empty=False)
    incidents = IncidentInputSerializer(many=True, required=False, default=list)
    group_notes = serializers.CharField(required=False, allow_blank=True, default="")

    def validate(self, attrs):
        if attrs["incidents"] and not attrs["group_notes"]:
            raise serializers.ValidationError({
                "group_notes": "При происшествии добавь пояснение о группе."
            })
        return attrs

class IncidentSerializer(serializers.ModelSerializer):
    climber_name = serializers.CharField(
        source="membership.climber.full_name", read_only=True
    )
    ascent_id = serializers.IntegerField(
        source="membership.team.ascent.id", read_only=True
    )

    class Meta:
        model = Incident
        fields = [
            "id", "membership", "climber_name", "ascent_id",
            "kind", "occurred_at", "details",
        ]

class PeriodSerializer(serializers.Serializer):
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    def validate(self, attrs):
        if attrs["date_to"] < attrs["date_from"]:
            raise serializers.ValidationError({
                "date_to": "Конец периода должен быть не раньше его начала."
            })
        return attrs

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id", "username", "email",
            "first_name", "last_name", "is_staff"
        ]
        read_only_fields = ["id", "username", "is_staff"]