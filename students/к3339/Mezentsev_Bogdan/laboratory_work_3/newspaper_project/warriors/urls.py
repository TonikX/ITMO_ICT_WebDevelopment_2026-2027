from django.urls import path

from .views import (
    SkillListCreateView,
    WarriorDetailView,
    WarriorProfessionListView,
    WarriorSkillsListView,
)

urlpatterns = [
    path("skills/", SkillListCreateView.as_view()),
    path("warriors/professions/", WarriorProfessionListView.as_view()),
    path("warriors/skills/", WarriorSkillsListView.as_view()),
    path("warriors/<int:pk>/", WarriorDetailView.as_view()),
]
