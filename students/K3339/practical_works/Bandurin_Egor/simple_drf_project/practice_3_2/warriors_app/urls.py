from django.urls import path

from . import views

urlpatterns = [
    path("skills/", views.SkillAPIView.as_view(), name="skills"),
    path("professions/", views.ProfessionListCreateView.as_view(), name="professions"),
    path("warriors/", views.WarriorListCreateView.as_view(), name="warriors"),
    path("warriors/professions/", views.WarriorProfessionListView.as_view(), name="warrior-professions"),
    path("warriors/skills/", views.WarriorSkillListView.as_view(), name="warrior-skills"),
    path("warriors/<int:pk>/", views.WarriorDetailView.as_view(), name="warrior-detail"),
]
