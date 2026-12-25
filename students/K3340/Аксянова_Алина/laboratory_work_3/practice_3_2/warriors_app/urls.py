from django.urls import path

from .views import (
    WarriorAPIView,
    SkillAPIView,
    WarriorProfessionsAPIView,
    WarriorSkillsAPIView,
    WarriorDetailAPIView,
)

app_name = "warriors_app"

urlpatterns = [
    path("warriors/", WarriorAPIView.as_view()),
    path("skills/", SkillAPIView.as_view()),

    path("warriors/professions/", WarriorProfessionsAPIView.as_view()),
    path("warriors/skills/", WarriorSkillsAPIView.as_view()),
    path("warriors/<int:pk>/", WarriorDetailAPIView.as_view()),
]
