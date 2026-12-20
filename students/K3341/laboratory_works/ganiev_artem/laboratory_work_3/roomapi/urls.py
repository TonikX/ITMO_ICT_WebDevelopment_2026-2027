from django.urls import include, path
from djoser.views import UserViewSet
from rest_framework.routers import SimpleRouter

from . import views


router = SimpleRouter()
router.register("buildings", views.BuildingViewSet)
router.register("features", views.FeatureViewSet)
router.register("rooms", views.RoomViewSet)
router.register("bookings", views.BookingViewSet, basename="my-bookings")
router.register("staff/bookings", views.StaffBookingViewSet, basename="staff-bookings")

urlpatterns = [
    path("api/", include(router.urls)),
    path("api/auth/users/", UserViewSet.as_view({"post": "create"})),
    path("api/auth/users/me/", UserViewSet.as_view({"get": "me", "patch": "me"})),
    path("api/auth/users/set_username/", UserViewSet.as_view({"post": "set_username"})),
    path("api/auth/users/set_password/", UserViewSet.as_view({"post": "set_password"})),
    path("api/auth/", include("djoser.urls.authtoken")),
    path("api/stats/<slug:metric>/", views.stats),
    path("", include("roomsite.urls")),
]
