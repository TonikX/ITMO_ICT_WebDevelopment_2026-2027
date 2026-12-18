from django.contrib.auth.views import LoginView
from django.urls import path

from . import views

app_name = "homework"
urlpatterns = [
    path("", views.board, name="board"),
    path("assignments/<int:pk>/", views.assignment_detail, name="assignment"),
    path("register/", views.register, name="register"),
    path("login/", LoginView.as_view(
        template_name="homework/login.html", template_engine="jinja2", redirect_authenticated_user=True
    ), name="login"),
    path("logout/", views.sign_out, name="logout"),
    path("journal/", views.journal, name="journal"),
    path("review/", views.review_queue, name="review_queue"),
    path("review/<int:pk>/", views.grade_submission, name="grade_submission"),
]
