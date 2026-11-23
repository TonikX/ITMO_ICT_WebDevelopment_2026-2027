from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # Эндпоинты Djoser (регистрация, профиль /auth/users/me/)
    path('api/auth/', include('djoser.urls')),
    # Эндпоинты Djoser для работы с токенами (/auth/token/login/, /auth/token/logout/)
    path('api/auth/', include('djoser.urls.authtoken')),
    # Эндпоинты ИС Библиотека
    path('api/library/', include('library.urls')),
]