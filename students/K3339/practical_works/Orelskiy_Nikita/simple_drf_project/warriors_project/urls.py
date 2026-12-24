from django.urls import path

from warriors_app import views

urlpatterns = [
    path("skills/", views.SkillView.as_view()),
    path("professions/", views.ProfessionView.as_view()),
    path("warriors/professions/", views.WarriorsWithProfessions.as_view()),
    path("warriors/skills/", views.WarriorsWithSkills.as_view()),
    path("warriors/<int:pk>/", views.WarriorCard.as_view()),
    path("warriors/list/", views.WarriorList.as_view()),
    path("warrior/create1", views.CreateWarrior.as_view()),
]
