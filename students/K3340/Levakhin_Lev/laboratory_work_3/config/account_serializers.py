from djoser.serializers import UserCreateSerializer, UserSerializer


class AccountCreateSerializer(UserCreateSerializer):
    class Meta(UserCreateSerializer.Meta):
        fields = ("id", "username", "password")


class AccountSerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        fields = ("id", "username")
