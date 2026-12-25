from django.urls import path

from . import views

urlpatterns = [
    path("skills/", views.SkillAPIView.as_view(), name="practice-skills"),
    path("professions/create/", views.ProfessionCreateAPIView.as_view()),
    path("professions/", views.ProfessionListCreateView.as_view()),
    path("warriors/", views.WarriorListCreateView.as_view(), name="practice-warriors"),
    path("warriors/professions/", views.WarriorProfessionView.as_view()),
    path("warriors/skills/", views.WarriorSkillsView.as_view()),
    path("warriors/<int:pk>/", views.WarriorDetailView.as_view(), name="practice-warrior-detail"),
]
