from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AircraftTypeViewSet,
    AircraftViewSet,
    AircraftsInRepairView,
    AirlineEmployeesCountView,
    AirlineNestedListView,
    AirlineViewSet,
    CrewAdmissionViewSet,
    CrewMemberViewSet,
    CrewNestedListView,
    CrewViewSet,
    EmployeeViewSet,
    FlightAvailableSeatsView,
    FlightNestedDetailView,
    FlightNestedListView,
    FlightViewSet,
    MostFrequentAircraftTypeView,
    OwnerFleetReportView,
    RouteNestedListView,
    RouteViewSet,
    TransitStopViewSet,
    UnderfilledRoutesView,
)

router = DefaultRouter()
router.register(r"airlines", AirlineViewSet, basename="airline")
router.register(r"aircraft-types", AircraftTypeViewSet, basename="aircraft-type")
router.register(r"aircrafts", AircraftViewSet, basename="aircraft")
router.register(r"employees", EmployeeViewSet, basename="employee")
router.register(r"routes", RouteViewSet, basename="route")
router.register(r"crews", CrewViewSet, basename="crew")
router.register(r"crew-members", CrewMemberViewSet, basename="crew-member")
router.register(r"flights", FlightViewSet, basename="flight")
router.register(r"transit-stops", TransitStopViewSet, basename="transit-stop")
router.register(r"crew-admissions", CrewAdmissionViewSet, basename="crew-admission")

urlpatterns = [
    # Вложенные GET-запросы (1:N и M2M) — размещаем до роутера, чтобы /nested/ не перехватывался как pk
    path("airlines/nested/", AirlineNestedListView.as_view(), name="airlines-nested"),
    path("flights/nested/", FlightNestedListView.as_view(), name="flights-nested"),
    path("flights/<int:pk>/nested/", FlightNestedDetailView.as_view(), name="flight-nested-detail"),
    path("routes/nested/", RouteNestedListView.as_view(), name="routes-nested"),
    path("crews/nested/", CrewNestedListView.as_view(), name="crews-nested"),

    # Аналитические запросы и отчёт по Варианту 14
    path(
        "analytics/most-frequent-aircraft-type/",
        MostFrequentAircraftTypeView.as_view(),
        name="analytics-most-frequent-aircraft-type",
    ),
    path(
        "analytics/underfilled-routes/",
        UnderfilledRoutesView.as_view(),
        name="analytics-underfilled-routes",
    ),
    path(
        "analytics/flight-seats/<int:flight_id>/",
        FlightAvailableSeatsView.as_view(),
        name="analytics-flight-seats",
    ),
    path(
        "analytics/aircrafts-in-repair/",
        AircraftsInRepairView.as_view(),
        name="analytics-aircrafts-in-repair",
    ),
    path(
        "analytics/airline-employees-count/",
        AirlineEmployeesCountView.as_view(),
        name="analytics-airline-employees-count",
    ),
    path(
        "analytics/owner-fleet-report/",
        OwnerFleetReportView.as_view(),
        name="analytics-owner-fleet-report",
    ),

    path("", include(router.urls)),
]
