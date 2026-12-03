from django.urls import path
from . import views

urlpatterns = [
    path("", views.assignment_list, name="assignment_list"),
    path(
        "assignments/<int:pk>/",
        views.assignment_detail,
        name="assignment_detail",
    ),
    path(
        "assignments/<int:pk>/submit/",
        views.submit_assignment,
        name="submit_assignment",
    ),
    path("gradebook/", views.gradebook, name="gradebook"),
    path(
    "teacher/submissions/",
    views.submission_queue,
    name="submission_queue",
    ),
    path(
        "teacher/submissions/<int:pk>/grade/",
        views.grade_submission,
        name="grade_submission",
),
]