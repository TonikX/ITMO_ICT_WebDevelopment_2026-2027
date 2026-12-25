# Отдельные настройки для запуска сервера ЛР3 вместе с клиентом ЛР4.
from .settings import *

INSTALLED_APPS = [*INSTALLED_APPS, 'corsheaders']
MIDDLEWARE = ['corsheaders.middleware.CorsMiddleware', *MIDDLEWARE]
CORS_ALLOWED_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
]
CORS_URLS_REGEX = r'^/(api|auth)/'

DJOSER = {
    **DJOSER,
    'LOGOUT_ON_PASSWORD_CHANGE': True,
    'SERIALIZERS': {
        **DJOSER.get('SERIALIZERS', {}),
        'current_user': 'config.lab4_serializers.CurrentUserSerializer',
    },
}
