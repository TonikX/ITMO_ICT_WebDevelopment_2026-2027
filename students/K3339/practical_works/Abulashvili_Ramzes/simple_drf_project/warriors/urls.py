from django.urls import path

from . import views


urlpatterns = [
    path("skills/", views.SkillAPIView.as_view()),
    path("professions/", views.ProfessionListCreate.as_view()),
    path("skill-assignments/", views.SkillAssignmentListCreate.as_view()),
    path("warriors/", views.WarriorListCreate.as_view()),
    path("warriors/professions/", views.WarriorProfessionList.as_view()),
    path("warriors/skills/", views.WarriorSkillsList.as_view()),
    path("warriors/<int:pk>/", views.WarriorDetail.as_view()),
]
