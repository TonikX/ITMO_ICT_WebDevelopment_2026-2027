from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('hotel.urls')),
    # Djoser: регистрация, профиль (users/me/) и вход по токену
    path('auth/', include('djoser.urls')),
    path('auth/', include('djoser.urls.authtoken')),
]