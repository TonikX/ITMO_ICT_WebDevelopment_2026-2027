from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    CleaningLogViewSet,
    CleaningScheduleViewSet,
    CleanerQueryView,
    ClientViewSet,
    CityClientsQueryView,
    CoGuestsQueryView,
    EmployeeViewSet,
    FreeRoomsQueryView,
    QuarterlyReportView,
    RoomGuestsQueryView,
    RoomViewSet,
    StayViewSet,
)

router = DefaultRouter()
router.register("rooms", RoomViewSet, basename="rooms")
router.register("clients", ClientViewSet, basename="clients")
router.register("stays", StayViewSet, basename="stays")
router.register("employees", EmployeeViewSet, basename="employees")
router.register("cleaning-schedule", CleaningScheduleViewSet, basename="cleaning-schedule")
router.register("cleaning-logs", CleaningLogViewSet, basename="cleaning-logs")

urlpatterns = router.urls + [
    # Информационные запросы
    path("queries/room-guests/", RoomGuestsQueryView.as_view()),
    path("queries/city-clients/", CityClientsQueryView.as_view()),
    path("queries/cleaner/", CleanerQueryView.as_view()),
    path("queries/free-rooms/", FreeRoomsQueryView.as_view()),
    path("queries/co-guests/", CoGuestsQueryView.as_view()),
    # Отчёт
    path("reports/quarterly/", QuarterlyReportView.as_view()),
]
