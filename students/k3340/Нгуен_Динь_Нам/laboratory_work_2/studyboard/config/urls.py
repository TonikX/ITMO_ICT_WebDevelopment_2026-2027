from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from board import views

admin.site.site_header = "TStudy — Администрирование"
admin.site.site_title = "TStudy"
admin.site.index_title = "Управление учебной доской"

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("accounts/logout/", views.logout_view, name="logout"),
    path("accounts/register/", views.register, name="register"),
    path("", include("board.urls")),
]