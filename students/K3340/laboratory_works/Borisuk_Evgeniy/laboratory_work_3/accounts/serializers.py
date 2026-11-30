"""Djoser serializers with explicit account fields."""

from djoser.serializers import UserCreateSerializer, UserSerializer

from accounts.models import User
from api.common import StrictInputMixin


class RegistrationSerializer(StrictInputMixin, UserCreateSerializer):
    """Register clients without accepting permission flags."""

    class Meta(UserCreateSerializer.Meta):
        model = User
        fields = ["id", "username", "email", "password", "first_name", "last_name"]
        read_only_fields = ["id"]


class ProfileSerializer(StrictInputMixin, UserSerializer):
    """Expose role information but allow editing only personal details."""

    class Meta(UserSerializer.Meta):
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "is_staff"]
        read_only_fields = ["id", "username", "is_staff"]

    def update(self, instance: User, validated_data: dict) -> User:
        """Save only profile fields, retaining concurrent account permission changes."""
        for name, value in validated_data.items():
            setattr(instance, name, value)
        if validated_data:
            instance.save(update_fields=list(validated_data))
        return instance
