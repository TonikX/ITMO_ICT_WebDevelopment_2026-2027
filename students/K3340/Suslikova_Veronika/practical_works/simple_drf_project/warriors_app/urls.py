from django.urls import path

from .views import (
    WarriorDetailAPIView,
    WarriorsWithProfessionsAPIView,
    WarriorsWithSkillsAPIView,
)


app_name = "warriors_app"

urlpatterns = [
    path(
        "warriors/professions/",
        WarriorsWithProfessionsAPIView.as_view(),
        name="warriors-with-professions",
    ),
    path(
        "warriors/skills/",
        WarriorsWithSkillsAPIView.as_view(),
        name="warriors-with-skills",
    ),
    path(
        "warriors/<int:pk>/",
        WarriorDetailAPIView.as_view(),
        name="warrior-detail",
    ),
]
