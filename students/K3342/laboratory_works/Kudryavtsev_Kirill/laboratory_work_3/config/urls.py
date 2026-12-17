from django.urls import include, path
from djoser.views import UserViewSet
from rest_framework.routers import SimpleRouter

from exchange import reports, views

router = SimpleRouter()
router.register("offices", views.OfficeViewSet)
router.register("brokers", views.BrokerViewSet)
router.register("manufacturers", views.ManufacturerViewSet)
router.register("products", views.ProductViewSet)
router.register("trade-sessions", views.TradeSessionViewSet)
router.register("lots", views.LotViewSet)
router.register("lot-items", views.LotItemViewSet)

urlpatterns = [
    path("api/auth/users/", UserViewSet.as_view({"post": "create"})),
    path("api/auth/users/me/", UserViewSet.as_view({"get": "me", "patch": "me"})),
    path("api/auth/users/set_password/", UserViewSet.as_view({"post": "set_password"})),
    path("api/auth/", include("djoser.urls.authtoken")),
    path("api/", include(router.urls)),
    path("api/reports/volume/", reports.volume),
    path("api/reports/top-manufacturer/", reports.top_manufacturer),
    path("api/reports/unoffered/", reports.unoffered),
    path("api/reports/expired/", reports.expired),
    path("api/reports/salaries/", reports.salaries),
    path("api/reports/latest-session/", reports.latest_session),
]
