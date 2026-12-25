from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
from djoser.views import UserViewSet

from zoo.views import RegistrationView, TokenLoginView, TokenLogoutView


urlpatterns = [
    path("", TemplateView.as_view(template_name="zoo/index.html"), name="zoo-ui"),
    path("admin/", admin.site.urls),
    path("api-auth/", include("rest_framework.urls")),
    path("api/auth/users/", RegistrationView.as_view({"get": "form", "post": "create"}), name="zoo-register"),
    path("api/auth/users/me/", UserViewSet.as_view({"get": "me"}), name="zoo-account"),
    path("api/auth/token/login/", TokenLoginView.as_view(), name="zoo-token"),
    path("api/auth/token/logout/", TokenLogoutView.as_view(), name="zoo-logout"),
    path("api/", include("zoo.urls")),
]
