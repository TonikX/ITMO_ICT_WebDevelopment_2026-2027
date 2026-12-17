from django.urls import path

from .views import (
    SkillAPIView,
    WarriorDetailAPIView,
    WarriorProfessionListAPIView,
    WarriorSkillsListAPIView,
)

urlpatterns = [
    path("skills/", SkillAPIView.as_view(), name="skill-list"),
    path(
        "warriors/professions/",
        WarriorProfessionListAPIView.as_view(),
        name="warrior-professions",
    ),
    path("warriors/skills/", WarriorSkillsListAPIView.as_view(), name="warrior-skills"),
    path("warriors/<int:pk>/", WarriorDetailAPIView.as_view(), name="warrior-detail"),
]
