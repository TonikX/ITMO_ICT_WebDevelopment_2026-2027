from django.urls import path

from . import views


urlpatterns = [
    path('skills/', views.SkillListCreate.as_view(), name='skill-list'),
    path('warriors/', views.WarriorListCreate.as_view(), name='warrior-list'),
    path('warriors/professions/', views.WarriorsWithProfessions.as_view(), name='warrior-professions'),
    path('warriors/skills/', views.WarriorsWithSkills.as_view(), name='warrior-skills'),
    path('warriors/<int:pk>/', views.WarriorDetail.as_view(), name='warrior-detail'),
]
