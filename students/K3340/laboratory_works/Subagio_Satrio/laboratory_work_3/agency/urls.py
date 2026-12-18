"""Маршруты REST API агентства."""

from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    ClientOrdersView,
    ClientViewSet,
    CompletedWorksView,
    ExecutorViewSet,
    ExecutorWorkloadView,
    MaterialViewSet,
    OrderItemViewSet,
    OrderViewSet,
    PaymentOrderViewSet,
    PaymentOrdersAnalyticsView,
    QuarterlyReportView,
    ServiceMaterialViewSet,
    ServicesByTypeView,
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

urlpatterns = [
    path('analytics/completed-works/', CompletedWorksView.as_view()),
    path('analytics/payment-orders/', PaymentOrdersAnalyticsView.as_view()),
    path('analytics/services-by-type/', ServicesByTypeView.as_view()),
    path('analytics/client-orders/', ClientOrdersView.as_view()),
    path('analytics/executor-workload/', ExecutorWorkloadView.as_view()),
    path('analytics/quarterly-report/', QuarterlyReportView.as_view()),
] + router.urls
