from django.urls import path

from . import views

urlpatterns = [
    path("skills/", views.SkillView.as_view()),
    path("warriors/professions/", views.WarriorProfessionListView.as_view()),
    path("warriors/skills/", views.WarriorSkillListView.as_view()),
    path("warriors/<int:pk>/", views.WarriorDetailView.as_view()),
    path("warriors/<int:pk>/delete/", views.WarriorDeleteView.as_view()),
    path("warriors/<int:pk>/update/", views.WarriorUpdateView.as_view()),
]
