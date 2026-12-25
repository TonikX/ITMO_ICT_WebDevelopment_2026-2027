import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG = BASE_DIR / "database.local.json"
database = json.loads(CONFIG.read_text(encoding="utf-8-sig")) if CONFIG.exists() else {}
SECRET_KEY = "django-insecure-lab3-practice-local"
DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
ROOT_URLCONF = "practice_site.urls"
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "rest_framework",
    "project_first_app",
    "warriors",
]
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
    },
]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": database.get("name", "web_lab_3_practice"),
        "USER": database.get("user", "postgres"),
        "PASSWORD": database.get("password", ""),
        "HOST": database.get("host", "127.0.0.1"),
        "PORT": database.get("port", 5432),
    },
}
AUTH_USER_MODEL = "project_first_app.CarOwner"
REST_FRAMEWORK = {"DEFAULT_AUTHENTICATION_CLASSES": []}
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_TZ = True
STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
