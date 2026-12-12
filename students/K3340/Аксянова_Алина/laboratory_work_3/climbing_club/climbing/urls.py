from rest_framework.routers import DefaultRouter

from .views import (
    ClimberViewSet,
    ClubViewSet,
    MembershipViewSet,
    MountainViewSet,
    RoutePointViewSet,
    RouteViewSet,
    TeamViewSet,
    AscentViewSet,
    IncidentViewSet,
)

router = DefaultRouter()
router.register("mountains", MountainViewSet)
router.register("routes", RouteViewSet)
router.register("route-points", RoutePointViewSet)

router.register("clubs", ClubViewSet)
router.register("climbers", ClimberViewSet)
router.register("teams", TeamViewSet)
router.register("memberships", MembershipViewSet)

router.register("ascents", AscentViewSet)

router.register("incidents", IncidentViewSet)

urlpatterns = router.urls