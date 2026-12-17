"""Project URL configuration."""

from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from api.schema import ClubUserViewSet as UserViewSet
from api.schema import LogoutView
from bookings.reports import BookingReportViewSet
from bookings.views import BookingViewSet
from club.views import BilliardTypeViewSet, OpeningHoursViewSet, TableViewSet, TariffViewSet

router = DefaultRouter()
router.register("billiard-types", BilliardTypeViewSet, basename="billiard-type")
router.register("tables", TableViewSet, basename="table")
router.register("tariffs", TariffViewSet, basename="tariff")
router.register("opening-hours", OpeningHoursViewSet, basename="opening-hours")
router.register("bookings", BookingViewSet, basename="booking")
router.register("reports", BookingReportViewSet, basename="report")

urlpatterns = [
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/", include(router.urls)),
    path("auth/users/", UserViewSet.as_view({"post": "create"}), name="register"),
    path("auth/users/me/", UserViewSet.as_view({"get": "me", "patch": "me"}), name="profile"),
    path(
        "auth/users/set_password/",
        UserViewSet.as_view({"post": "set_password"}),
        name="set-password",
    ),
    path("auth/token/logout/", LogoutView.as_view(), name="token-logout"),
    path("auth/", include("djoser.urls.authtoken")),
]
