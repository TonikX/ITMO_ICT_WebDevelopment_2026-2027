from django.urls import path

from . import views


urlpatterns = [
    path("", views.ConferenceListView.as_view(), name="conference_list"),
    path("participants/", views.ParticipantListView.as_view(), name="participants"),
    path(
        "conferences/<slug:slug>/",
        views.ConferenceDetailView.as_view(),
        name="conference_detail",
    ),
    path(
        "conferences/<slug:slug>/register/",
        views.SpeakerRegistrationCreateView.as_view(),
        name="registration_create",
    ),
    path(
        "conferences/<slug:slug>/review/",
        views.ConferenceReviewCreateView.as_view(),
        name="review_create",
    ),
    path("my-registrations/", views.MyRegistrationListView.as_view(), name="my_registrations"),
    path(
        "registrations/<int:pk>/edit/",
        views.SpeakerRegistrationUpdateView.as_view(),
        name="registration_update",
    ),
    path(
        "registrations/<int:pk>/delete/",
        views.SpeakerRegistrationDeleteView.as_view(),
        name="registration_delete",
    ),
]
