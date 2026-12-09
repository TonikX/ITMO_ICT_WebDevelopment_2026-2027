from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from club import views, analytics
from practice.views import WarriorViewSet

router = DefaultRouter()
router.register("clubs", views.ClubViewSet)
router.register("climbers", views.ClimberViewSet)
router.register("mountains", views.MountainViewSet)
router.register("ascents", views.AscentViewSet)
router.register("participations", views.ParticipationViewSet)
router.register("warriors", WarriorViewSet)
urlpatterns = [
    path("admin/", admin.site.urls),
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.authtoken")),
    path("api-auth/", include("rest_framework.urls")),
    path("api/", include(router.urls)),
    path("api/analytics/climbers/", analytics.climbers),
    path("api/analytics/groups/", analytics.groups),
    path("api/analytics/visitors/", analytics.visitors),
    path("api/analytics/unvisited/", analytics.unvisited),
    path("api/analytics/counts/", analytics.counts),
    path("api/analytics/report/", analytics.report),
]
