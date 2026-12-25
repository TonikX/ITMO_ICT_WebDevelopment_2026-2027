from djoser.serializers import UserSerializer


class ProfileSerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        fields = ("id", "username", "email", "is_staff")
        read_only_fields = ("id", "username", "is_staff")
