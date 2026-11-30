"""The seven required HTTP operations of practice 3.2."""

from django.urls import path

from warriors.views import (
    SkillListCreateView,
    WarriorDetailView,
    WarriorProfessionListView,
    WarriorSkillsListView,
)

urlpatterns = [
    path("skills/", SkillListCreateView.as_view(), name="skills"),
    path("warriors/professions/", WarriorProfessionListView.as_view(), name="warrior-professions"),
    path("warriors/skills/", WarriorSkillsListView.as_view(), name="warrior-skills"),
    path("warriors/<int:pk>/", WarriorDetailView.as_view(), name="warrior-detail"),
]
