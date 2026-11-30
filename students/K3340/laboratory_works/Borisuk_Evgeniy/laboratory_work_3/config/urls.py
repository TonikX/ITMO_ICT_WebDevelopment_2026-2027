"""Project URL configuration."""

from django.urls import include, path
from djoser.views import UserViewSet
from rest_framework.routers import DefaultRouter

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
    path("api/", include(router.urls)),
    path("auth/users/", UserViewSet.as_view({"post": "create"}), name="register"),
    path("auth/users/me/", UserViewSet.as_view({"get": "me", "patch": "me"}), name="profile"),
    path(
        "auth/users/set_password/",
        UserViewSet.as_view({"post": "set_password"}),
        name="set-password",
    ),
    path("auth/", include("djoser.urls.authtoken")),
]
