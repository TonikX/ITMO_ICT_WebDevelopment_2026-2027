from django.contrib.auth.views import LoginView
from django.urls import path

from . import views

urlpatterns = [
    path("", views.flight_list, name="flight_list"),
    path("flights/<int:pk>/", views.flight_detail, name="flight_detail"),
    path("flights/<int:pk>/book/", views.booking_form, {"create": True}, name="book"),
    path("flights/<int:pk>/review/", views.add_review, name="add_review"),
    path("bookings/", views.my_bookings, name="my_bookings"),
    path("bookings/<int:pk>/edit/", views.booking_form, name="booking_edit"),
    path("bookings/<int:pk>/delete/", views.booking_delete, name="booking_delete"),
    path("bookings/<int:pk>/ticket/", views.issue_ticket, name="issue_ticket"),
    path("signup/", views.signup, name="signup"),
    path("login/", LoginView.as_view(
        template_name="form.jinja",
        extra_context={"title": "Вход", "button": "Войти"},
    ), name="login"),
    path("logout/", views.signout, name="logout"),
]
