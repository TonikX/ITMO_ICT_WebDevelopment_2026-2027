from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views
from .forms import LoginForm

urlpatterns = [
    path("", views.HomeworkListView.as_view(), name="homework_list"),
    path("homework/create/", views.HomeworkCreateView.as_view(), name="homework_create"),
    path("homework/<int:pk>/", views.homework_detail, name="homework_detail"),
    path("homework/<int:pk>/update/", views.HomeworkUpdateView.as_view(), name="homework_update"),
    path("homework/<int:pk>/delete/", views.HomeworkDeleteView.as_view(), name="homework_delete"),
    path("homework/<int:pk>/submit/", views.submit, name="submit"),
    path("my/", views.my_submissions, name="my_submissions"),
    path("grades/", views.grades, name="grades"),
    path("signup/", views.signup, name="signup"),
    path("login/", LoginView.as_view(
        template_name="board/form.html",
        authentication_form=LoginForm,
        extra_context={"title": "Вход"},
    ), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
]
