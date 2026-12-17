from django.urls import path

from . import views

urlpatterns = [
    path("", views.flight_list, name="flight_list"),
    path("signup/", views.signup, name="signup"),
    path("logout/", views.signout, name="logout"),
    path("flights/<int:flight_id>/", views.flight_detail, name="flight_detail"),
    path("flights/<int:flight_id>/reserve/", views.reservation_form, name="reserve"),
    path("flights/<int:flight_id>/review/", views.review_create, name="review_create"),
    path("flights/<int:flight_id>/passengers/", views.passengers, name="passengers"),
    path("reservations/", views.my_reservations, name="my_reservations"),
    path("reservations/<int:reservation_id>/edit/", views.reservation_form, name="reservation_edit"),
    path("reservations/<int:reservation_id>/delete/", views.reservation_delete, name="reservation_delete"),
]
