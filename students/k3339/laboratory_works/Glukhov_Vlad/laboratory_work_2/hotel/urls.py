from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import include, path

from bookings import views
from project_first_app.views import owners

urlpatterns = [
    path("", views.rooms, name="rooms"),
    path("rooms/<int:pk>/", views.room_detail, name="room"),
    path("rooms/<int:room_id>/reserve/", views.reservation_form, name="reserve"),
    path("reservations/", views.reservations, name="reservations"),
    path("reservations/<int:pk>/edit/", views.reservation_form, name="edit"),
    path("reservations/<int:pk>/cancel/", views.cancel, name="cancel"),
    path("reservations/<int:pk>/review/", views.review, name="review"),
    path("guests/", views.guests, name="guests"),
    path("signup/", views.signup, name="signup"),
    path("login/", auth.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("admin/", admin.site.urls),
    path("practice/", include("project_first_app.urls")),
    path("owner/<int:pk>/", owners),
]
