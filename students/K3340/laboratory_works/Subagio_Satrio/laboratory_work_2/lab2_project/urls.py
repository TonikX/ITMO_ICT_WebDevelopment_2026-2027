"""Корневые маршруты проекта ЛР2."""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),

    # Вход/выход — встроенные представления Django.
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='tours/login.html'),
        name='login',
    ),
    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout',
    ),

    # Всё остальное — приложение tours.
    path('', include('tours.urls')),
]
