from django.urls import path
from warriors import views

urlpatterns = [
    path("api/skills/", views.Skills.as_view()),
    path("api/professions/", views.Professions.as_view()),
    path("api/warriors/", views.Warriors.as_view()),
    path("api/warriors/professions/", views.WithProfessions.as_view()),
    path("api/warriors/skills/", views.WithSkills.as_view()),
    path("api/warriors/<int:pk>/", views.Detail.as_view()),
]
