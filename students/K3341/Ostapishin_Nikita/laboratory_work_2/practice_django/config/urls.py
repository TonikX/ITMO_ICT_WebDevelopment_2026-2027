from django.contrib import admin
from django.contrib.auth import views
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", views.LoginView.as_view(template_name="form.html")),
    path("", include("project_first_app.urls")),
]
