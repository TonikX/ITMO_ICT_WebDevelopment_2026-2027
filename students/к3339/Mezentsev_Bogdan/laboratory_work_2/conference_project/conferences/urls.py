from django.urls import path

from .views import ConferenceDetailView, ConferenceListView, create_registration, my_registrations, \
    update_registration, delete_registration, create_review, participants_table, create_conference

app_name = "conferences"

urlpatterns = [
    path("", ConferenceListView.as_view(), name="list"),
    path("<int:pk>/", ConferenceDetailView.as_view(), name="detail"),
    path("create/", create_conference, name="create"),
    path(
        "registrations/",
        my_registrations,
        name="my_registrations",
    ),
    path(
        "<int:pk>/register/",
        create_registration,
        name="create_registration",
    ),
    path(
        "registrations/<int:pk>/edit/",
        update_registration,
        name="update_registration",
    ),
    path(
        "registrations/<int:pk>/delete/",
        delete_registration,
        name="delete_registration",
    ),
    path(
        "<int:pk>/reviews/create/",
        create_review,
        name="create_review",
    ),
    path(
        "participants/",
        participants_table,
        name="participants",
    ),
]
