from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Club, Mountain, AscentStatus, Incident, Ascent, AscentParticipant

User = get_user_model()


class UserCustomSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "full_name", "role", "club")

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            full_name=validated_data.get("full_name", ""),
            role=validated_data.get("role", "alpinist"),
            club=validated_data.get("club", None)
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    club_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "username", "email", "full_name", "role", "club", "club_name", "phone", "address", "is_staff", "is_superuser",)

    def get_club_name(self, obj):
        return obj.club.name if obj.club_id else None


class ClubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = "__all__"


class MountainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mountain
        fields = "__all__"


class AscentStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = AscentStatus
        fields = "__all__"


class IncidentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incident
        fields = "__all__"


class AscentParticipantSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="user",
        write_only=True
    )

    class Meta:
        model = AscentParticipant
        fields = "__all__"


class AscentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ascent
        fields = "__all__"


class AscentDetailSerializer(serializers.ModelSerializer):
    mountain = MountainSerializer(read_only=True)
    status = AscentStatusSerializer(read_only=True)
    participants = AscentParticipantSerializer(many=True, read_only=True)

    class Meta:
        model = Ascent
        fields = "__all__"
