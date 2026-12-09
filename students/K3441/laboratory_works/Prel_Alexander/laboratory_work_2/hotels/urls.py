from django.urls import path
from . import views

app_name = "hotels"
urlpatterns = [
    path("rooms/<int:pk>/", views.room_detail, name="room_detail"),
    path("rooms/<int:room_id>/book/", views.booking_create, name="booking_create"),
    path("rooms/<int:room_id>/review/", views.review_create, name="review_create"),
    path("my-bookings/", views.my_bookings, name="my_bookings"),
    path("bookings/<int:pk>/edit/", views.booking_edit, name="booking_edit"),
    path("bookings/<int:pk>/delete/", views.booking_delete, name="booking_delete"),
    path("staff/bookings/", views.staff_bookings, name="staff_bookings"),
    path("staff/bookings/<int:pk>/status/", views.change_status, name="change_status"),
    path("staff/guests/", views.guests_report, name="guests_report"),
]
