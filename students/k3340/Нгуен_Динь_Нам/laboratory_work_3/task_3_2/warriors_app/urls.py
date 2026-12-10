from django.urls import path
from .views import (
    SkillAPIView,
    SkillCreateView,
    WarriorProfessionListAPIView,
    WarriorSkillListAPIView,
    WarriorDetailAPIView,
    WarriorDeleteAPIView,
    WarriorUpdateAPIView
)

app_name = "warriors_app"
urlpatterns = [
    path("skills/", SkillAPIView.as_view(), name="skill_list"),
    path("skill/create/", SkillCreateView.as_view(), name="skill_create"),

    path(
        "warriors/professions/",
        WarriorProfessionListAPIView.as_view(),
        name="warrior_professions"
    ),
    path(
        "warriors/skills/",
        WarriorSkillListAPIView.as_view(),
        name="warrior_skills"
    ),
    path(
        "warriors/<int:pk>/",
        WarriorDetailAPIView.as_view(),
        name="warrior_detail"
    ),
    path(
        "warriors/<int:pk>/delete/",
        WarriorDeleteAPIView.as_view(),
        name="warrior_delete"
    ),
    path(
        "warriors/<int:pk>/update/",
        WarriorUpdateAPIView.as_view(),
        name="warrior_update"
    ),
]