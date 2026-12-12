from django.urls import path

from . import views


app_name = "warriors"
urlpatterns = [
    path("skills/", views.SkillAPIView.as_view(), name="skills"),
    path("professions/", views.ProfessionListCreateView.as_view(), name="professions"),
    path("", views.WarriorListCreateView.as_view(), name="warriors"),
    path("with-professions/", views.WarriorProfessionListView.as_view(), name="with-professions"),
    path("with-skills/", views.WarriorSkillListView.as_view(), name="with-skills"),
    path("<int:pk>/", views.WarriorDetailView.as_view(), name="detail"),
    path("skill-links/", views.WarriorSkillCreateView.as_view(), name="skill-links"),
]
