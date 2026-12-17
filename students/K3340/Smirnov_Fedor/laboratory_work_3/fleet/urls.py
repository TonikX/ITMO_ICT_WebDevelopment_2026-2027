from django.urls import path
from rest_framework.routers import SimpleRouter

from . import views

router = SimpleRouter()
router.register("classes", views.DriverClassViewSet)
router.register("rates", views.PayRateViewSet)
router.register("bus-types", views.BusTypeViewSet)
router.register("buses", views.BusViewSet)
router.register("routes", views.RouteViewSet)
router.register("drivers", views.DriverViewSet)
router.register("shifts", views.WorkScheduleViewSet)
router.register("absences", views.ServiceAbsenceViewSet)

urlpatterns = router.urls + [
    path("reports/route-hours/", views.route_hours),
    path("reports/route-duration/", views.route_duration),
    path("reports/absences/", views.absences_by_day),
    path("reports/driver-classes/", views.driver_classes),
    path("reports/fleet/", views.fleet_summary),
]
