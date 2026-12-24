from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    RoomTypeViewSet,
    FloorViewSet,
    RoomViewSet,
    ClientViewSet,
    StayViewSet,
    StaffViewSet,
    CleaningScheduleViewSet,
    RoomClientsAnalyticsView,
    ClientsByCityAnalyticsView,
    ClientCleanerAnalyticsView,
    FreeRoomsAnalyticsView,
    SamePeriodClientsAnalyticsView,
    QuarterlyReportView,
)

router = DefaultRouter()
router.register("room-types", RoomTypeViewSet)
router.register("floors", FloorViewSet)
router.register("rooms", RoomViewSet)
router.register("clients", ClientViewSet)
router.register("stays", StayViewSet)
router.register("staff", StaffViewSet)
router.register("schedules", CleaningScheduleViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("analytics/room-clients/", RoomClientsAnalyticsView.as_view(), name="analytics-room-clients"),
    path("analytics/clients-by-city/", ClientsByCityAnalyticsView.as_view(), name="analytics-clients-by-city"),
    path("analytics/client-cleaner/", ClientCleanerAnalyticsView.as_view(), name="analytics-client-cleaner"),
    path("analytics/free-rooms/", FreeRoomsAnalyticsView.as_view(), name="analytics-free-rooms"),
    path("analytics/same-period-clients/", SamePeriodClientsAnalyticsView.as_view(), name="analytics-same-period-clients"),
    path("analytics/quarterly-report/", QuarterlyReportView.as_view(), name="analytics-quarterly-report"),
]