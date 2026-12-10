from djoser.serializers import (
    UserCreatePasswordRetypeSerializer,
    UserSerializer as DjoserUserSerializer,
)
from django.contrib.auth import get_user_model


class RegistrationSerializer(UserCreatePasswordRetypeSerializer):
    class Meta(UserCreatePasswordRetypeSerializer.Meta):
        model = get_user_model()
        fields = ["id", "username", "email", "first_name", "last_name", "password"]


class UserSerializer(DjoserUserSerializer):
    class Meta(DjoserUserSerializer.Meta):
        model = get_user_model()
        fields = ["id", "username", "email", "first_name", "last_name", "is_staff"]
        read_only_fields = ["id", "username", "is_staff"]
