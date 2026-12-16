from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("room-types", views.RoomTypeViewSet)
router.register("floors", views.FloorViewSet)
router.register("rooms", views.RoomViewSet)
router.register("guests", views.GuestViewSet)
router.register("stays", views.StayViewSet)
router.register("employees", views.EmployeeViewSet)
router.register("cleaning-schedule", views.CleaningScheduleViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("analytics/guests-by-city/", views.GuestsByCityView.as_view()),
    path("analytics/cleaners/", views.CleanersView.as_view()),
    path("analytics/cohabitants/", views.CohabitantsView.as_view()),
    path("reports/quarterly/", views.QuarterReportView.as_view()),
]
