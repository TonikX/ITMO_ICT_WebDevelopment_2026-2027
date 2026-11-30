from django.urls import path

from . import views

urlpatterns = [
    path("skills/", views.SkillList.as_view()),
    path("skills/create/", views.SkillCreate.as_view()),
    path("profession/create/", views.ProfessionCreate.as_view()),
    path("warriors/professions/", views.WarriorsWithProfessions.as_view()),
    path("warriors/skills/", views.WarriorsWithSkills.as_view()),
    path("warriors/create/", views.WarriorCreate.as_view()),
    path("warriors/<int:pk>/", views.WarriorDetail.as_view()),
]
