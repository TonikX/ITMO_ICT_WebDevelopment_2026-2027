from pathlib import Path

from warriors_project.settings import *  # noqa: F403

INSTALLED_APPS = [*INSTALLED_APPS, "corsheaders"]  # noqa: F405
MIDDLEWARE = ["corsheaders.middleware.CorsMiddleware", *MIDDLEWARE]  # noqa: F405
CORS_ALLOWED_ORIGINS = ["http://127.0.0.1:5174", "http://localhost:5174"]
CORS_URLS_REGEX = r"^/war/"
ROOT_URLCONF = "practice_urls"
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": Path(__file__).with_name("practice.sqlite3"),
    },
}
