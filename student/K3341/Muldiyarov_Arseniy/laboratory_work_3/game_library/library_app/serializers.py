from django.utils import timezone
from rest_framework import serializers
from .models import Studio, Genre, Platform, Game, GameGenre, GamePlatform, LibraryEntry


class StudioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Studio
        fields = ['id', 'name', 'country']


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['id', 'name']


class PlatformSerializer(serializers.ModelSerializer):
    class Meta:
        model = Platform
        fields = ['id', 'name']


class GameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Game
        fields = ['id', 'title', 'studio', 'description']


class GameGenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameGenre
        fields = ['id', 'game', 'genre']


class GamePlatformSerializer(serializers.ModelSerializer):
    class Meta:
        model = GamePlatform
        fields = ['id', 'game', 'platform', 'release_date']


class ReleaseSerializer(serializers.ModelSerializer):
    platform = PlatformSerializer(read_only=True)

    class Meta:
        model = GamePlatform
        fields = ['id', 'platform', 'release_date']


class StudioGamesSerializer(StudioSerializer):
    games = GameSerializer(many=True, read_only=True)

    class Meta(StudioSerializer.Meta):
        fields = StudioSerializer.Meta.fields + ['games']


class GameDetailSerializer(GameSerializer):
    studio = StudioSerializer(read_only=True)
    genres = GenreSerializer(many=True, read_only=True)
    platforms = ReleaseSerializer(source='releases', many=True, read_only=True)

    class Meta(GameSerializer.Meta):
        fields = GameSerializer.Meta.fields + ['genres', 'platforms']


class LibraryEntrySerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True, default=serializers.CurrentUserDefault())
    game_title = serializers.CharField(source='game_platform.game.title', read_only=True)
    platform_name = serializers.CharField(source='game_platform.platform.name', read_only=True)

    class Meta:
        model = LibraryEntry
        fields = ['id', 'user', 'game_platform', 'game_title', 'platform_name',
                  'status', 'minutes', 'rating', 'added_on', 'completed_on']
        read_only_fields = ['added_on']

    def validate(self, attrs):
        instance = self.instance
        status = attrs.get('status', instance.status if instance else LibraryEntry.Status.PLANNED)
        completed = attrs.get('completed_on', instance.completed_on if instance else None)
        added = instance.added_on if instance else timezone.localdate()

        if status == LibraryEntry.Status.COMPLETED:
            if completed is None:
                raise serializers.ValidationError({'completed_on': 'Укажите дату завершения.'})
            if completed < added:
                raise serializers.ValidationError({'completed_on': 'Дата раньше добавления игры.'})
        elif completed is not None:
            raise serializers.ValidationError({'completed_on': 'Дата допустима только для completed.'})
        return attrs
