from django.urls import path, include
from rest_framework.routers import DefaultRouter, APIRootView
from rest_framework.permissions import AllowAny
from . import views

class PublicAPIRoot(APIRootView):
    permission_classes = [AllowAny]


class LibraryRouter(DefaultRouter):
    APIRootView = PublicAPIRoot


router = LibraryRouter()
router.register('studios', views.StudioViewSet)
router.register('genres', views.GenreViewSet)
router.register('platforms', views.PlatformViewSet)
router.register('games', views.GameViewSet)
router.register('game-genres', views.GameGenreViewSet)
router.register('game-platforms', views.GamePlatformViewSet)
router.register('library', views.LibraryEntryViewSet, basename='library')

urlpatterns = [
    path('stats/genres/', views.genres_stats),
    path('stats/platforms/', views.platforms_stats),
    path('stats/popularity/', views.popularity_stats),
    path('stats/my/', views.my_stats),
    path('', include(router.urls)),
]
