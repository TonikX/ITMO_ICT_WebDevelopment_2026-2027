from django.urls import path

from . import views

urlpatterns = [
    path("skills/", views.SkillListCreateView.as_view(), name="skill-list"),
    path("professions/", views.ProfessionListCreateView.as_view(), name="profession-list"),
    path("warriors/", views.WarriorListCreateView.as_view(), name="warrior-list"),
    path("warriors/skills/", views.WarriorSkillsView.as_view(), name="warrior-skills"),
    path("warriors/<int:pk>/", views.WarriorDetailView.as_view(), name="warrior-detail"),
]
