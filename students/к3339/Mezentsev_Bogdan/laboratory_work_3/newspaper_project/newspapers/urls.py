from rest_framework.routers import DefaultRouter

from .views import (
    DeliveryViewSet,
    NewspaperViewSet,
    PostOfficeViewSet,
    PrintingViewSet,
    PrintShopViewSet,
    ReleaseViewSet,
)

router = DefaultRouter()
router.register("newspapers", NewspaperViewSet)
router.register("releases", ReleaseViewSet)
router.register("print-shops", PrintShopViewSet)
router.register("post-offices", PostOfficeViewSet)
router.register("printings", PrintingViewSet)
router.register("deliveries", DeliveryViewSet)

urlpatterns = router.urls
