from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from api_common.views import ApiIndex

urlpatterns = [
    path("api/hotel/", include("hotel_api.urls")),
    path("", RedirectView.as_view(url="/api/", permanent=False)),
    path("api/", ApiIndex.as_view(), name="api-root"),
    path("api/auth/", include("djoser.urls")),
    path("api/auth/", include("djoser.urls.authtoken")),
    path("api/practice/", include("warriors_app.urls")),
    path("api-auth/", include("rest_framework.urls")),
    path("admin/", admin.site.urls),
]
