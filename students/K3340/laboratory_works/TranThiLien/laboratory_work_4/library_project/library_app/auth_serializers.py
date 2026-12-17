from django.contrib.auth import get_user_model
from djoser.serializers import UserSerializer

User = get_user_model()


class LibraryUserSerializer(UserSerializer):
    """
    Пользователь для /auth/users/me/.

    Логин (username) меняется отдельным запросом /auth/users/set_username/,
    пароль — /auth/users/set_password/ (оба требуют текущий пароль).
    """

    class Meta(UserSerializer.Meta):
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'date_joined')
        read_only_fields = ('username', 'date_joined')
