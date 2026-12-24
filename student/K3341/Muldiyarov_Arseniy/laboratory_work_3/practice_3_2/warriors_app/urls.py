from django.urls import path
from . import views

urlpatterns = [
    path('skills/', views.SkillListCreate.as_view()),
    path('professions/', views.ProfessionListCreate.as_view()),
    path('warriors/', views.WarriorListCreate.as_view()),
    path('warriors/professions/', views.WarriorProfessionList.as_view()),
    path('warriors/skills/', views.WarriorSkillList.as_view()),
    path('warriors/<int:pk>/', views.WarriorDetail.as_view()),
    path('skill-links/', views.SkillLinkListCreate.as_view()),
    path('skill-links/<int:pk>/', views.SkillLinkDetail.as_view()),
]
