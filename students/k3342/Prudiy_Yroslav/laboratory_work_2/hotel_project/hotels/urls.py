from django.urls import path

from .views import (
    GuestReportView,
    HotelDetailView,
    HotelListView,
    ReservationCreateView,
    ReservationDeleteView,
    ReservationListView,
    ReservationUpdateView,
    ReviewCreateView,
)


app_name = "hotels"

urlpatterns = [
    path("", HotelListView.as_view(), name="hotel_list"),
    path("hotels/<int:pk>/", HotelDetailView.as_view(), name="hotel_detail"),
    path(
        "room-types/<int:room_type_pk>/reserve/",
        ReservationCreateView.as_view(),
        name="reservation_create",
    ),
    path("reservations/", ReservationListView.as_view(), name="reservation_list"),
    path(
        "reservations/<int:pk>/update/",
        ReservationUpdateView.as_view(),
        name="reservation_update",
    ),
    path(
        "reservations/<int:pk>/delete/",
        ReservationDeleteView.as_view(),
        name="reservation_delete",
    ),
    path(
        "reservations/<int:reservation_pk>/review/",
        ReviewCreateView.as_view(),
        name="review_create",
    ),
    path("staff/guests/", GuestReportView.as_view(), name="guest_report"),
]
