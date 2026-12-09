from django.urls import include, path
from rest_framework.routers import SimpleRouter

from orders import reports
from orders.views import MaterialViewSet, OrderViewSet, PartModelViewSet, PrinterViewSet

router = SimpleRouter(use_regex_path=False)
router.register("orders", OrderViewSet, basename="order")
router.register("part-models", PartModelViewSet, basename="part-model")
router.register("materials", MaterialViewSet)
router.register("printers", PrinterViewSet)

urlpatterns = [
    path("api/auth/", include("djoser.urls")),
    path("api/auth/", include("djoser.urls.authtoken")),
    path("api/", include(router.urls)),
    path("api/reports/orders-by-status/", reports.orders_by_status),
    path("api/reports/orders-by-material/", reports.orders_by_material),
    path("api/reports/printed-items/", reports.printed_items),
    path("api/reports/avg-completion-time/", reports.avg_completion_time),
]
