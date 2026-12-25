"""Учебный API для практики 4.2 с моделью Warrior из 3.2."""
from pathlib import Path
import sys
import django
from django.conf import settings

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parents[2] / 'laboratory_work_3/practical_works/practice_3_2'))
settings.configure(
    SECRET_KEY='practice-local-only',
    ALLOWED_HOSTS=['localhost', '127.0.0.1'],
    ROOT_URLCONF=__name__,
    INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes', 'rest_framework', 'corsheaders', 'warriors'],
    MIDDLEWARE=['corsheaders.middleware.CorsMiddleware'],
    CORS_ALLOWED_ORIGINS=['http://localhost:5173', 'http://127.0.0.1:5173'],
    DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': root / 'practice.sqlite3'}},
    REST_FRAMEWORK={'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination', 'PAGE_SIZE': 20,
                    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer']},
    DEFAULT_AUTO_FIELD='django.db.models.BigAutoField',
)
django.setup()
from django.core.management import call_command
from django.urls import path
from rest_framework import generics, serializers
from warriors.models import Warrior


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ['id', 'name', 'race']


urlpatterns = [
    path('warriors/list/', generics.ListAPIView.as_view(
        queryset=Warrior.objects.order_by('-id'), serializer_class=WarriorSerializer)),
    path('warrior/create1', generics.CreateAPIView.as_view(serializer_class=WarriorSerializer)),
]

if __name__ == '__main__':
    call_command('migrate', interactive=False, verbosity=0)
    call_command('runserver', '127.0.0.1:8001', use_reloader=False)
