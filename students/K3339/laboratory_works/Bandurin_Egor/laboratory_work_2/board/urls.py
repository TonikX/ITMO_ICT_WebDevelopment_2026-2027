from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", LoginView.as_view(template_name="tasks/form.html", extra_context={
        "page_title": "Вход в учебную доску", "submit_label": "Войти", "is_auth_form": True,
    }), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("", include("tasks.urls")),
]
