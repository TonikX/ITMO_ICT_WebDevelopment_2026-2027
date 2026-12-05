from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from board import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.assignments, name="assignments"),
    path("register/", views.register, name="register"),
    path(
        "login/",
        LoginView.as_view(template_name="form.html", extra_context={"title": "Вход"}),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("assignments/<int:pk>/", views.assignment_detail, name="assignment_detail"),
    path(
        "submissions/<int:pk>/grade/", views.grade_submission, name="grade_submission"
    ),
    path("gradebook/", views.gradebook, name="gradebook"),
]
