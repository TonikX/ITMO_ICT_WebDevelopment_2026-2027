"""Корневые маршруты API аэропорта и аутентификации Djoser"""

from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("api/airport/schema/", SpectacularAPIView.as_view(), name="airport-schema"),
    path(
        "api/airport/docs/",
        SpectacularSwaggerView.as_view(url_name="airport-schema"),
        name="airport-docs",
    ),
    path("api/airport/auth/", include("djoser.urls")),
    path("api/airport/auth/", include("djoser.urls.authtoken")),
    path("api/airport/", include("airport.urls")),
]
