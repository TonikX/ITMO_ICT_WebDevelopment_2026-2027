from django.urls import include, path
from djoser.views import UserViewSet


urlpatterns = [
    path("api/auth/users/", UserViewSet.as_view({"post": "create"}), name="user-create"),
    path(
        "api/auth/users/me/",
        UserViewSet.as_view({"get": "me"}),
        name="user-me",
    ),
    path("api/auth/", include("djoser.urls.authtoken")),
    path("api/", include("flights.urls")),
]
