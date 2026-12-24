from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from reception import views

router = DefaultRouter()
router.register("floors", views.FloorViewSet)
router.register("rooms", views.RoomViewSet)
router.register("guests", views.GuestViewSet)
router.register("employees", views.EmployeeViewSet)
router.register("shifts", views.ShiftViewSet)
router.register("stays", views.StayViewSet, basename="stay")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/availability/", views.availability),
    path("api/search/<slug:kind>/", views.lookup),
    path("api/reports/quarterly/", views.quarterly_report),
    path("api/practice/", include("practice.urls")),
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.authtoken")),
    path("api-auth/", include("rest_framework.urls")),
]
