from django.urls import path
from .views import *

urlpatterns = [
    path('warriors/', WarriorListAPIView.as_view()),
    path('warriors/<int:pk>/', WarriorDetailAPIView.as_view()),
    path('warriors/<int:pk>/delete/', WarriorDestroyAPIView.as_view()),
    path('warriors/<int:pk>/update/', WarriorUpdateAPIView.as_view()),
    path('skills/', SkillListCreateAPIView.as_view()),
    path('skills/<int:pk>/', SkillRetrieveUpdateDestroyAPIView.as_view()),
]
