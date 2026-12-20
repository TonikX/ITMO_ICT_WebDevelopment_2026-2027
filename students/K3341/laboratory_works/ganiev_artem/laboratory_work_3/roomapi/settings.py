import sys
from pathlib import Path


# The previous lab owns the shared ORM, migration, and server-rendered site.
LAB2_ROOT = Path(__file__).resolve().parents[2] / "laboratory_work_2"
sys.path.insert(0, str(LAB2_ROOT))

from roomsite.settings import *  # noqa: E402,F403


ROOT_URLCONF = "roomapi.urls"
INSTALLED_APPS = [
    *INSTALLED_APPS,
    "corsheaders",
    "rest_framework",
    "rest_framework.authtoken",
    "djoser",
    "roomapi",
]
MIDDLEWARE = ["corsheaders.middleware.CorsMiddleware", *MIDDLEWARE]
CORS_ALLOWED_ORIGINS = ["http://127.0.0.1:5175", "http://localhost:5175"]
CORS_URLS_REGEX = r"^/api/"
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.TokenAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 5,
}
DJOSER = {
    "USER_CREATE_PASSWORD_RETYPE": True,
    "LOGOUT_ON_PASSWORD_CHANGE": True,
    "SERIALIZERS": {"current_user": "roomapi.serializers.ProfileSerializer"},
}
