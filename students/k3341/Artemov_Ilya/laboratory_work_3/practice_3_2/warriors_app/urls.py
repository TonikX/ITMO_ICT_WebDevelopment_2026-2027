from django.urls import path

from .views import SkillAPIView, WarriorDetailView, WarriorProfessionListView, WarriorSkillsListView

urlpatterns = [
    path("skills/", SkillAPIView.as_view(), name="skill-list-create"),
    path("warriors/professions/", WarriorProfessionListView.as_view(), name="warrior-professions"),
    path("warriors/skills/", WarriorSkillsListView.as_view(), name="warrior-skills"),
    path("warriors/<int:pk>/", WarriorDetailView.as_view(), name="warrior-detail"),
]
