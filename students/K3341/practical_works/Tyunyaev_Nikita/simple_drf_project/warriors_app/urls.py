from django.urls import path

from .views import (
    ProfessionCreateAPIView,
    ProfessionCreateView,
    SkillAPIView,
    SkillCreateAPIView,
    WarriorAPIView,
    WarriorDeleteAPIView,
    WarriorDetailAPIView,
    WarriorListAPIView,
    WarriorProfessionsListAPIView,
    WarriorSkillsListAPIView,
    WarriorUpdateAPIView,
)

app_name = "warriors_app"

urlpatterns = [
    path("warriors/", WarriorAPIView.as_view(), name="warriors_api"),
    path("warriors/list/", WarriorListAPIView.as_view(), name="warriors_list"),
    path("warriors/professions/", WarriorProfessionsListAPIView.as_view(), name="warriors_professions"),
    path("warriors/skills/", WarriorSkillsListAPIView.as_view(), name="warriors_skills"),
    path("warriors/<int:pk>/", WarriorDetailAPIView.as_view(), name="warrior_detail"),
    path("warriors/<int:pk>/update/", WarriorUpdateAPIView.as_view(), name="warrior_update"),
    path("warriors/<int:pk>/delete/", WarriorDeleteAPIView.as_view(), name="warrior_delete"),
    path("profession/create/", ProfessionCreateView.as_view(), name="profession_create"),
    path("profession/generic_create/", ProfessionCreateAPIView.as_view(), name="profession_generic_create"),
    path("skills/", SkillAPIView.as_view(), name="skills_list"),
    path("skills/create/", SkillCreateAPIView.as_view(), name="skills_create"),
]
