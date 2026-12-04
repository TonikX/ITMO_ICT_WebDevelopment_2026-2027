from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import *
from .analytics import *

router = DefaultRouter()

router.register('offices', BrokerageOfficeViewSet)
router.register('brokers', BrokerViewSet)
router.register('sessions', TradingSessionViewSet)
router.register('product-types', ProductTypeViewSet)
router.register('units', MeasurementUnitViewSet)
router.register('manufacturers', ManufacturerViewSet)
router.register('products', ProductViewSet)
router.register('lots', LotViewSet)
router.register('lot-items', LotItemViewSet)
router.register('deals', DealViewSet)
router.register('contributions', OfficeContributionViewSet)
router.register('broker-payments', BrokerPaymentViewSet)
router.register('manufacturer-payments', ManufacturerPaymentViewSet)


urlpatterns = router.urls + [
    path('analytics/product-quantity/', ProductQuantityAPIView.as_view()),
    path('analytics/top-manufacturer/', TopManufacturerAPIView.as_view()),
    path('analytics/unlisted-products/', UnlistedProductsAPIView.as_view()),
    path('analytics/expired-products/', ExpiredProductsAPIView.as_view()),
    path('analytics/broker-salary/', BrokerSalaryAPIView.as_view()),
    path('reports/latest-trading/', LatestTradingReportAPIView.as_view()),
]

