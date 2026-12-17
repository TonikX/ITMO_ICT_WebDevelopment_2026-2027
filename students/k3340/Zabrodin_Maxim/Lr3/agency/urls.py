from rest_framework.routers import SimpleRouter
from .reports import ReportViewSet
from rest_framework.routers import DefaultRouter

from .views import (
    ApplicationViewSet,
    ClientViewSet,
    EmployeeViewSet,
    MaterialViewSet,
    ServiceTypeViewSet,
    ServiceViewSet,
    PaymentOrderViewSet,
)

router = DefaultRouter()
router.register("applications", ApplicationViewSet, basename="application")
router.register("clients", ClientViewSet)
router.register("employees", EmployeeViewSet)
router.register("service-types", ServiceTypeViewSet)
router.register("services", ServiceViewSet)
router.register("materials", MaterialViewSet)
router.register("payment-orders", PaymentOrderViewSet)
router.register("reports", ReportViewSet, basename="report")
urlpatterns = router.urls
