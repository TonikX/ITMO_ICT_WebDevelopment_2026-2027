from django.urls import path

from .views import (
    SkillAPIView,
    WarriorCreateAPIView,
    WarriorDeleteAPIView,
    WarriorFullAPIView,
    WarriorListAPIView,
    WarriorProfessionsListAPIView,
    WarriorSkillsListAPIView,
    WarriorUpdateAPIView,
)

app_name = "warriors_app"

urlpatterns = [
    path("skills/", SkillAPIView.as_view()),
    path("warriors/", WarriorListAPIView.as_view()),
    path("warriors/professions/", WarriorProfessionsListAPIView.as_view()),
    path("warriors/skills/", WarriorSkillsListAPIView.as_view()),
    path("warriors/create/", WarriorCreateAPIView.as_view()),
    path("warrior/<int:pk>/full/", WarriorFullAPIView.as_view()),
    path("warrior/<int:pk>/delete/", WarriorDeleteAPIView.as_view()),
    path("warrior/<int:pk>/update/", WarriorUpdateAPIView.as_view()),
]
