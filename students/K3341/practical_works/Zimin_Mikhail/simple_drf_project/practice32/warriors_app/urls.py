from django.urls import path

from .views import (
    SkillListCreateView,
    WarriorDetailView,
    WarriorProfessionListView,
    WarriorSkillsListView,
)

urlpatterns = [
    path("skills/", SkillListCreateView.as_view(), name="skill-list-create"),
    path("warriors/professions/", WarriorProfessionListView.as_view(), name="warriors-professions"),
    path("warriors/skills/", WarriorSkillsListView.as_view(), name="warriors-skills"),
    path("warriors/<int:pk>/", WarriorDetailView.as_view(), name="warrior-detail"),
]
