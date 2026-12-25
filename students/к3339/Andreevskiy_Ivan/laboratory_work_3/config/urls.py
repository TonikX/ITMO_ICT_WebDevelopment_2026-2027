from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

urlpatterns = [
    path(
        "",
        lambda request: JsonResponse(
            {
                "project": "hotel_management",
                "hotel_api": "/api/",
                "practice_3_2": "/practice/3-2/",
                "admin": "/admin/",
                "auth": "/auth/",
            }
        ),
    ),
    path("admin/", admin.site.urls),
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.authtoken")),
    path("api-auth/", include("rest_framework.urls")),
    path("practice/3-2/", include("warriors.urls")),
    path("api/", include("hotels.urls")),
]
