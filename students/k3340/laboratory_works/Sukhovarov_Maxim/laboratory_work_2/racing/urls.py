from django.urls import path
from . import views

app_name = "racing"
urlpatterns = [
    path("", views.home, name="home"),
    path("races/", views.race_list, name="races"),
    path("races/<int:pk>/", views.race_detail, name="race_detail"),
    path("drivers/", views.drivers, name="drivers"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
    path("profile/", views.profile, name="profile"),
    path("races/<int:pk>/register/", views.register_driver, name="register_driver"),
    path(
        "registration/<int:pk>/edit/", views.edit_registration, name="edit_registration"
    ),
    path(
        "registration/<int:pk>/delete/",
        views.delete_registration,
        name="delete_registration",
    ),
    path("races/<int:pk>/comment/", views.add_comment, name="add_comment"),
]
