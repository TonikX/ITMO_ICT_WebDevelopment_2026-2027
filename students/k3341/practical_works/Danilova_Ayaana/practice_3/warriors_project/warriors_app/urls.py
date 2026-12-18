from django.urls import path

from . import views

app_name = "warriors_app"

urlpatterns = [
    path("warriors/", views.WarriorAPIView.as_view(), name="warriors"),
    path("profession/create/", views.ProfessionCreateView.as_view(), name="profession-create"),
    path("skills/", views.SkillAPIView.as_view(), name="skills"),
    path("warriors/list/", views.WarriorListAPIView.as_view(), name="warrior-list"),
    path(
        "profession/generic_create/",
        views.ProfessionCreateAPIView.as_view(),
        name="profession-generic-create",
    ),
    path(
        "warriors/with-professions/",
        views.WarriorProfessionListAPIView.as_view(),
        name="warrior-professions",
    ),
    path("warriors/with-skills/", views.WarriorSkillsListAPIView.as_view(), name="warrior-skills"),
    path("warriors/<int:pk>/", views.WarriorDetailAPIView.as_view(), name="warrior-detail"),
    path("warriors/<int:pk>/delete/", views.WarriorDeleteAPIView.as_view(), name="warrior-delete"),
    path("warriors/<int:pk>/edit/", views.WarriorUpdateAPIView.as_view(), name="warrior-update"),
]
