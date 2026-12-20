from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", auth.LoginView.as_view(
        template_name="form.jinja",
        extra_context={"title": "Вход", "submit_label": "Войти"},
    ), name="login"),
    path("accounts/logout/", auth.LogoutView.as_view(), name="logout"),
    path("", include("rooms.urls")),
]
