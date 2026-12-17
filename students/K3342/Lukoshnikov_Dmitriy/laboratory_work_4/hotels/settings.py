import mimetypes
from pathlib import Path
from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent
DATA = BASE_DIR / '.local'
DATA.mkdir(exist_ok=True)
SECRET_FILE = DATA / 'django.key'
if not SECRET_FILE.exists():
    SECRET_FILE.write_text(get_random_secret_key(), encoding='utf-8')
SECRET_KEY = SECRET_FILE.read_text(encoding='utf-8')
DEBUG = True
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']
ROOT_URLCONF = 'hotels.urls'
CLIENT_DIR = BASE_DIR / 'client' / 'dist'
INSTALLED_APPS = [
    'django.contrib.admin', 'django.contrib.auth', 'django.contrib.contenttypes', 'django.contrib.sessions',
    'django.contrib.messages', 'django.contrib.staticfiles', 'rest_framework', 'rest_framework.authtoken',
    'corsheaders', 'djoser', 'project_first_app', 'warriors_app', 'exchange_app'
]
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware'
]
TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [CLIENT_DIR],
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': ['django.template.context_processors.request', 'django.contrib.auth.context_processors.auth', 'django.contrib.messages.context_processors.messages']}
}]
DATABASES = {'default': {
    'TIME_ZONE': 'GMT',
    'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres', 'USER': 'lr4',
    'PASSWORD': (DATA / 'db.key').read_text(encoding='ascii').strip(), 'HOST': '127.0.0.1', 'PORT': '55434'
}}
AUTH_USER_MODEL = 'project_first_app.User'
AUTH_PASSWORD_VALIDATORS = [{'NAME': 'django.contrib.auth.password_validation.' + name} for name in ['UserAttributeSimilarityValidator', 'MinimumLengthValidator', 'CommonPasswordValidator', 'NumericPasswordValidator']]
LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'Europe/Moscow'
USE_TZ = True
STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
REST_FRAMEWORK = {'DEFAULT_AUTHENTICATION_CLASSES': ['rest_framework.authentication.TokenAuthentication', 'rest_framework.authentication.SessionAuthentication']}
DJOSER = {
    'LOGIN_FIELD': 'username',
    'LOGOUT_ON_PASSWORD_CHANGE': True,
    'SERIALIZERS': {'current_user': 'hotels.serializers.ProfileSerializer'}
}
CORS_ALLOWED_ORIGINS = ['http://localhost:5173', 'http://127.0.0.1:5173']

mimetypes.add_type('text/javascript', '.js')
mimetypes.add_type('text/css', '.css')
