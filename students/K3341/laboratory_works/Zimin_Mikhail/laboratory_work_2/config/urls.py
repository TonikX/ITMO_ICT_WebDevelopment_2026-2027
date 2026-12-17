from django.contrib import admin
from django.contrib.auth.views import LoginView
from django.urls import include, path

admin.site.site_header = "Табло рейсов · управление"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", LoginView.as_view(template_name="flights/login.html"), name="login"),
    path("", include("flights.urls")),
]
