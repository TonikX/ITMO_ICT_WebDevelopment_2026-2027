from config.settings import *

DJOSER = {"SERIALIZERS": {"current_user": "profile4.ProfileSerializer"}}
ROOT_URLCONF = "urls4"
INSTALLED_APPS = [*INSTALLED_APPS, "corsheaders"]
MIDDLEWARE = ["corsheaders.middleware.CorsMiddleware", *MIDDLEWARE]
CORS_ALLOWED_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]
