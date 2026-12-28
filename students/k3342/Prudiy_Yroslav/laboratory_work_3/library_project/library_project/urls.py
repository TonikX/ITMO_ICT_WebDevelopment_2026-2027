from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('api/', include('library_app.urls')),
    path('admin/', admin.site.urls),
    path('auth/', include('djoser.urls')),
    path('auth/', include('djoser.urls.authtoken')),
    path('api-auth/', include('rest_framework.urls')),
]
