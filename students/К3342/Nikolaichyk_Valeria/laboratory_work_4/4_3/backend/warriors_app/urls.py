from django.urls import path
from .views import (
    SkillListView,
    WarriorProfessionListView,
    WarriorSkillsListView,
    WarriorDetailView,
    WarriorDeleteView,
    WarriorUpdateView,
)

urlpatterns = [
    path('skills/', SkillListView.as_view(), name='skill-list'),

    path('warriors/professions/', WarriorProfessionListView.as_view(),
         name='warriors-professions'),

    path('warriors/skills/', WarriorSkillsListView.as_view(),
         name='warriors-skills'),

    path('warriors/<int:id>/', WarriorDetailView.as_view(),
         name='warrior-detail'),

    path('warriors/<int:id>/delete/', WarriorDeleteView.as_view(),
         name='warrior-delete'),

    path('warriors/<int:id>/update/', WarriorUpdateView.as_view(),
         name='warrior-update'),
]