from django.urls import path

from . import views


urlpatterns = [
    path("", views.room_list, name="catalog"),
    path("rooms/<int:pk>/", views.room_detail, name="room-detail"),
    path("accounts/register/", views.register, name="register"),
    path("bookings/", views.mine, name="mine"),
    path("bookings/new/", views.edit_booking, name="booking-create"),
    path("bookings/<int:pk>/edit/", views.edit_booking, name="booking-edit"),
    path("bookings/<int:pk>/delete/", views.delete_booking, name="booking-delete"),
    path("moderation/", views.moderation, name="moderation"),
    path("moderation/<int:pk>/", views.decide, name="booking-decide"),
]
