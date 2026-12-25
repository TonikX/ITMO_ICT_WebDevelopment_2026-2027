from django.urls import path
from rest_framework.routers import SimpleRouter

from .analytics import AirlineFlightCountsView, AirlineRatingsView, OccupancyView, PopularDestinationsView
from .views import AirlineViewSet, AirportViewSet, FlightViewSet, ReservationViewSet, ReviewViewSet


router = SimpleRouter()
router.register("airports", AirportViewSet)
router.register("airlines", AirlineViewSet)
router.register("flights", FlightViewSet, basename="flight")
router.register("reservations", ReservationViewSet, basename="reservation")
router.register("reviews", ReviewViewSet, basename="review")

urlpatterns = [
    path("analytics/occupancy/<int:flight_id>/", OccupancyView.as_view(), name="flight-occupancy"),
    path("analytics/flight-counts/", AirlineFlightCountsView.as_view(), name="airline-flight-counts"),
    path(
        "analytics/destinations/<str:airport_code>/",
        PopularDestinationsView.as_view(),
        name="popular-destinations",
    ),
    path("analytics/airline-ratings/", AirlineRatingsView.as_view(), name="airline-ratings"),
    *router.urls,
]
