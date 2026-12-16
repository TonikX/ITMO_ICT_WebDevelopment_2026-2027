from rest_framework.routers import DefaultRouter

from .views import (
    BusTypeViewSet, BusViewSet, RouteViewSet, PassportDriverViewSet,
    DriverClassViewSet, DriverViewSet, SalaryTariffViewSet,
    DriverAssignmentViewSet, WorkShiftViewSet,
)


router = DefaultRouter()
router.register("bus-types", BusTypeViewSet)
router.register("buses", BusViewSet)
router.register("routes", RouteViewSet)
router.register("passports", PassportDriverViewSet)
router.register("driver-classes", DriverClassViewSet)
router.register("drivers", DriverViewSet)
router.register("salary-tariffs", SalaryTariffViewSet)
router.register("assignments", DriverAssignmentViewSet)
router.register("shifts", WorkShiftViewSet)

urlpatterns = router.urls
