from django.urls import path
from .views import (
    SkillAPIView,
    SkillCreateView,
    ProfessionCreateView,
    WarriorProfessionListAPIView,
    WarriorSkillListAPIView,
    WarriorDetailAPIView,
    WarriorDeleteAPIView,
    WarriorUpdateAPIView,
)

app_name = "warriors_app"

urlpatterns = [
    path("skills/", SkillAPIView.as_view()),
    path("skills/create/", SkillCreateView.as_view()),
    path("profession/create/", ProfessionCreateView.as_view()),
    path("warriors/professions/", WarriorProfessionListAPIView.as_view()),
    path("warriors/skills/", WarriorSkillListAPIView.as_view()),
    path("warriors/<int:pk>/", WarriorDetailAPIView.as_view()),
    path("warriors/<int:pk>/delete/", WarriorDeleteAPIView.as_view()),
    path("warriors/<int:pk>/update/", WarriorUpdateAPIView.as_view()),
]