from django.contrib import admin
from django.urls import include, path
from djoser.views import UserViewSet

urlpatterns = [
    path("admin/", admin.site.urls),
    path("auth/users/", UserViewSet.as_view({"post": "create"})),
    path("auth/users/me/", UserViewSet.as_view({"get": "me", "patch": "me"})),
    path("auth/users/set_password/", UserViewSet.as_view({"post": "set_password"})),
    path("auth/", include("djoser.urls.authtoken")),
    path("api/", include("clinic_api.urls")),
]
