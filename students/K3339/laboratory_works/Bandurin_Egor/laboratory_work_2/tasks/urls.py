from django.urls import path
from . import views

app_name = "tasks"
urlpatterns = [
    path("", views.task_list, name="list"),
    path("signup/", views.signup, name="signup"),
    path("tasks/add/", views.task_edit, name="create"),
    path("tasks/<int:pk>/", views.task_detail, name="detail"),
    path("tasks/<int:pk>/edit/", views.task_edit, name="edit"),
    path("mine/", views.my_submissions, name="mine"),
    path("review/", views.review, name="review"),
    path("submissions/<int:pk>/", views.submission_detail, name="submission"),
    path("submissions/<int:pk>/grade/", views.grade, name="grade"),
    path("gradebook/", views.gradebook, name="gradebook"),
]
