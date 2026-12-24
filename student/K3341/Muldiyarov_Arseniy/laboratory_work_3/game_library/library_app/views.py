from django.db.models import Count, Avg, Sum
from django.db.models.deletion import ProtectedError
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import Studio, Genre, Platform, Game, GameGenre, GamePlatform, LibraryEntry
from .serializers import (
    StudioSerializer, GenreSerializer, PlatformSerializer, GameSerializer,
    GameGenreSerializer, GamePlatformSerializer, StudioGamesSerializer,
    GameDetailSerializer, LibraryEntrySerializer,
)
from .permissions import CatalogPermission


class CatalogViewSet(viewsets.ModelViewSet):
    permission_classes = [CatalogPermission]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({'detail': 'Сначала удалите связанные записи.'},
                            status=status.HTTP_409_CONFLICT)


class StudioViewSet(CatalogViewSet):
    queryset = Studio.objects.order_by('id')
    serializer_class = StudioSerializer

    @action(detail=True, methods=['get'])
    def games(self, request, pk=None):
        studio = self.get_object()
        return Response(StudioGamesSerializer(studio).data)


class GenreViewSet(CatalogViewSet):
    queryset = Genre.objects.order_by('id')
    serializer_class = GenreSerializer


class PlatformViewSet(CatalogViewSet):
    queryset = Platform.objects.order_by('id')
    serializer_class = PlatformSerializer


class GameViewSet(CatalogViewSet):
    queryset = Game.objects.select_related('studio').order_by('id')
    serializer_class = GameSerializer

    @action(detail=True, methods=['get'])
    def details(self, request, pk=None):
        game = self.get_object()
        return Response(GameDetailSerializer(game).data)


class GameGenreViewSet(CatalogViewSet):
    queryset = GameGenre.objects.order_by('id')
    serializer_class = GameGenreSerializer


class GamePlatformViewSet(CatalogViewSet):
    queryset = GamePlatform.objects.order_by('id')
    serializer_class = GamePlatformSerializer


class LibraryEntryViewSet(viewsets.ModelViewSet):
    serializer_class = LibraryEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LibraryEntry.objects.filter(user=self.request.user).select_related(
            'game_platform__game', 'game_platform__platform'
        ).order_by('id')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@api_view(['GET'])
@permission_classes([AllowAny])
def genres_stats(request):
    rows = Genre.objects.annotate(game_count=Count('games', distinct=True)).values(
        'id', 'name', 'game_count').order_by('-game_count', 'name')
    return Response(list(rows))


@api_view(['GET'])
@permission_classes([AllowAny])
def platforms_stats(request):
    rows = Platform.objects.annotate(game_count=Count('games', distinct=True)).values(
        'id', 'name', 'game_count').order_by('-game_count', 'name')
    return Response(list(rows))


@api_view(['GET'])
@permission_classes([AllowAny])
def popularity_stats(request):
    rows = Game.objects.annotate(
        user_count=Count('releases__library_entries__user', distinct=True),
        average_rating=Avg('releases__library_entries__rating'),
    ).values('id', 'title', 'user_count', 'average_rating').order_by('-user_count', 'title')
    return Response(list(rows))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_stats(request):
    rows = LibraryEntry.objects.filter(user=request.user).values('status').annotate(
        game_count=Count('id'), total_minutes=Sum('minutes')
    ).order_by('status')
    return Response(list(rows))
