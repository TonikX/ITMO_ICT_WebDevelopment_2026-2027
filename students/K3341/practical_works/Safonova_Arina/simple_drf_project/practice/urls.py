from django.urls import path

from warriors import views

urlpatterns = [
    path('skills/', views.SkillView.as_view()),
    path('abilities/', views.AbilityCreate.as_view()),
    path('professions/', views.ProfessionList.as_view()),
    path('warriors/', views.WarriorList.as_view()),
    path('warriors/professions/', views.WarriorProfessions.as_view()),
    path('warriors/skills/', views.WarriorSkills.as_view()),
    path('warriors/<int:pk>/', views.WarriorDetail.as_view()),
]
