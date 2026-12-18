from pathlib import Path
from secrets import token_urlsafe

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = token_urlsafe(48)
INSTALLED_APPS = ["django.contrib.auth", "django.contrib.contenttypes", "practice_3_1"]
AUTH_USER_MODEL = "practice_3_1.CarOwner"
DATABASES = {"default": {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": BASE_DIR / "practice.sqlite3",
}}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LANGUAGE_CODE = "ru"
USE_TZ = True
