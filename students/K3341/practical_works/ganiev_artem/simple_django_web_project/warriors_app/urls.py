from django.urls import path

from . import views


urlpatterns = [
    path("", views.WarriorListCreate.as_view(), name="warrior-list"),
    path("<int:pk>/", views.WarriorDetail.as_view(), name="warrior-detail"),
    path("with-professions/", views.WarriorProfessions.as_view(), name="warrior-professions"),
    path("with-skills/", views.WarriorSkills.as_view(), name="warrior-skills"),
    path("skills/", views.SkillListCreate.as_view(), name="skill-list"),
    path("professions/", views.ProfessionListCreate.as_view(), name="profession-list"),
]
