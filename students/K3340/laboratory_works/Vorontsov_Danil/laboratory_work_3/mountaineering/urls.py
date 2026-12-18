from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import analytics, views

router = DefaultRouter()
router.register("clubs", views.ClubViewSet)
router.register("climbers", views.ClimberViewSet)
router.register("mountains", views.MountainViewSet)
router.register("ascents", views.AscentViewSet)
router.register("participations", views.ParticipationViewSet)

urlpatterns = [
    path("analytics/climbers-by-period/", analytics.climbers_by_period),
    path("analytics/ascents-by-period/", analytics.ascents_by_period),
    path("analytics/climbers-per-mountain/", analytics.climbers_per_mountain),
    path("analytics/unattempted-mountains/", analytics.unattempted_mountains),
    path("analytics/ascents-per-climber/", analytics.ascents_per_climber),
    path("reports/ascents/", analytics.ascent_report),
    path("", include(router.urls)),
]
