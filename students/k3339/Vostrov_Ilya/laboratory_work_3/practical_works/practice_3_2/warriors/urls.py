from django.urls import path
from . import views
urlpatterns = [
    path('skills/', views.SkillAPIView.as_view()),
    path('warriors/professions/', views.WarriorProfessions.as_view()),
    path('warriors/skills/', views.WarriorSkills.as_view()),
    path('warriors/<int:pk>/', views.WarriorDetail.as_view()),
    path('warriors/create/', views.WarriorCreate.as_view()),
    path('professions/', views.ProfessionList.as_view()),
    path('assignments/', views.AssignmentList.as_view()),
]
