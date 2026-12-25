from django.urls import path
from . import views

urlpatterns = [
    path('skills/', views.SkillAPIView.as_view()),
    path('professions/', views.ProfessionListCreateView.as_view()),
    path('warrior-skills/', views.SkillOfWarriorListCreateView.as_view()),
    path('warrior-skills/<int:pk>/', views.SkillOfWarriorDetailView.as_view()),
    path('warriors/', views.WarriorListCreateView.as_view()),
    path('warriors/professions/', views.WarriorProfessionListView.as_view()),
    path('warriors/skills/', views.WarriorSkillsListView.as_view()),
    path('warriors/<int:pk>/', views.WarriorDetailView.as_view()),
]
