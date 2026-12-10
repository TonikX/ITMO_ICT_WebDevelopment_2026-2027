"""Корневые маршруты API аэропорта и аутентификации Djoser"""

from django.urls import include, path

urlpatterns = [
    path("api/airport/auth/", include("djoser.urls")),
    path("api/airport/auth/", include("djoser.urls.authtoken")),
    path("api/airport/", include("airport.urls")),
]
