from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from library.navigation import demo_home
from library.views import UserViewSet

auth_router = DefaultRouter()
auth_router.register("users", UserViewSet)

urlpatterns = [
    path("", demo_home, name="demo-home"),
    path("admin/", admin.site.urls),
    path("api/", include("library.urls")),
    path("api-auth/", include("rest_framework.urls")),
    path("auth/", include(auth_router.urls)),
    path("auth/", include("djoser.urls.authtoken")),
]
