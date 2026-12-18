"""Маршруты REST API агентства."""

from rest_framework.routers import DefaultRouter

from .views import (
    ClientViewSet,
    ExecutorViewSet,
    MaterialViewSet,
    OrderItemViewSet,
    OrderViewSet,
    PaymentOrderViewSet,
    ServiceMaterialViewSet,
    ServiceTypeViewSet,
    ServiceViewSet,
    UnitViewSet,
)

router = DefaultRouter()
router.register('clients', ClientViewSet)
router.register('executors', ExecutorViewSet, basename='executor')
router.register('service-types', ServiceTypeViewSet)
router.register('units', UnitViewSet)
router.register('materials', MaterialViewSet)
router.register('services', ServiceViewSet, basename='service')
router.register('service-materials', ServiceMaterialViewSet)
router.register('orders', OrderViewSet, basename='order')
router.register('order-items', OrderItemViewSet)
router.register('payment-orders', PaymentOrderViewSet)

urlpatterns = router.urls
