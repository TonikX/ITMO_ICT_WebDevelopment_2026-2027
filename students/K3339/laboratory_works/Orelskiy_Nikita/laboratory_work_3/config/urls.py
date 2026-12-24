from django.urls import include, path
from djoser.views import TokenCreateView, TokenDestroyView, UserViewSet
from rest_framework.routers import SimpleRouter

from journal import statistics, views

router = SimpleRouter()
router.register("clubs", views.ClubViewSet)
router.register("sections", views.SectionViewSet, basename="section")
router.register("climbers", views.ClimberViewSet, basename="climber")
router.register("mountains", views.MountainViewSet)
router.register("ascents", views.AscentViewSet)

urlpatterns = [
    path("api/", views.index),
    path("api/", include(router.urls)),
    path("api/accounts/", views.accounts),
    path("api/auth/users/", UserViewSet.as_view({"post": "create"})),
    path("api/auth/users/me/", UserViewSet.as_view({"get": "me", "patch": "me"})),
    path("api/auth/users/set_password/", UserViewSet.as_view({"post": "set_password"})),
    path("api/auth/token/login/", TokenCreateView.as_view()),
    path("api/auth/token/logout/", TokenDestroyView.as_view()),
    path("api/stats/climbers/", statistics.climbers),
    path("api/stats/ascents/", statistics.ascents),
    path("api/stats/mountains/", statistics.mountains),
    path("api/stats/unused/", statistics.unused),
    path("api/stats/history/", statistics.history),
    path("api/report/", statistics.report),
]
