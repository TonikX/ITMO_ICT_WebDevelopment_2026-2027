from django.urls import path
from .views import *

app_name = "warriors_app"

urlpatterns = [
    path('warriors/', WarriorAPIView.as_view()),
    path('profession/create/', ProfessionCreateView.as_view()),
    path('skills/', SkillAPIView.as_view()),
    path('skills/create/', SkillCreateView.as_view()),
    path("warriors/delete/<int:id>/", WarriorDeleteView.as_view()),
    path("warriors_profession/", WarriorProfessionListView.as_view()),
    path("warriors_skills/", WarriorSkillsListView.as_view()),
    path("warriors/<int:id>/", WarriorFullView.as_view()),
    path("warriors/update/<int:id>/", WarriorUpdateView.as_view()),
]