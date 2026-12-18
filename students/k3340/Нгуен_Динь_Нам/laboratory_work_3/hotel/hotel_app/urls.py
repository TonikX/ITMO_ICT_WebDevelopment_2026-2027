from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    RoomTypeViewSet,
    FloorViewSet,
    RoomViewSet,
    ClientViewSet,
    StayViewSet,
    EmployeeViewSet,
    CleaningScheduleViewSet
)
from .report_views import (
    RoomClientsReportView,
    CityClientsReportView,
    CleanersReportView,
    FreeRoomsReportView,
    SamePeriodClientsReportView,
    QuarterlyReportView
)

router = DefaultRouter()
router.register("room-types", RoomTypeViewSet)
router.register("floors", FloorViewSet)
router.register("rooms", RoomViewSet)
router.register("clients", ClientViewSet)
router.register("stays", StayViewSet)
router.register("employees", EmployeeViewSet)
router.register("cleaning-schedules", CleaningScheduleViewSet)

urlpatterns = [
    path(
        "reports/room-clients/",
        RoomClientsReportView.as_view(),
        name="room-clients-report"
    ),
    path(
        "reports/clients-by-city/",
        CityClientsReportView.as_view(),
        name="clients-by-city-report"
    ),
    path(
        "reports/cleaners/",
        CleanersReportView.as_view(),
        name="cleaners-report"
    ),
    path(
        "reports/free-rooms/",
        FreeRoomsReportView.as_view(),
        name="free-rooms-report"
    ),
    path(
        "reports/same-period-clients/",
        SamePeriodClientsReportView.as_view(),
        name="same-period-clients-report"
    ),
    path(
        "reports/quarterly/",
        QuarterlyReportView.as_view(),
        name="quarterly-report"
    ),
] + router.urls