"""Учебный сервер. Из ЛР4: python practice/backend.py migrate; python practice/backend.py runserver 127.0.0.1:8001."""

import sys
from pathlib import Path

from django.conf import settings

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "laboratory_work_3"))

settings.configure(
    SECRET_KEY="local-vue-practice",
    DEBUG=True,
    ALLOWED_HOSTS=["127.0.0.1", "localhost"],
    ROOT_URLCONF=__name__,
    INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "rest_framework", "corsheaders", "practice"],
    MIDDLEWARE=["corsheaders.middleware.CorsMiddleware", "django.middleware.common.CommonMiddleware"],
    DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": HERE / "practice.sqlite3"}},
    DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
    CORS_ALLOWED_ORIGINS=["http://127.0.0.1:5173", "http://localhost:5173"],
    REST_FRAMEWORK={
        "DEFAULT_AUTHENTICATION_CLASSES": [],
        "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
        "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.LimitOffsetPagination",
        "PAGE_SIZE": 20,
    },
)

import django

django.setup()

from django.core.management import execute_from_command_line
from django.urls import path
from rest_framework import generics, serializers

from practice.models import Profession, Warrior


class WarriorSerializer(serializers.ModelSerializer):
    race = serializers.ChoiceField(choices=[("s", "Student"), ("d", "Developer"), ("t", "Teamlead")])

    class Meta:
        model = Warrior
        fields = ["id", "name", "race"]

    def create(self, validated_data):
        profession, _ = Profession.objects.get_or_create(title="Практика Vue")
        return Warrior.objects.create(profession=profession, **validated_data)


urlpatterns = [
    path("warriors/list/", generics.ListAPIView.as_view(
        queryset=Warrior.objects.order_by("-id"), serializer_class=WarriorSerializer,
    )),
    path("warrior/create1", generics.CreateAPIView.as_view(serializer_class=WarriorSerializer)),
]

if __name__ == "__main__":
    execute_from_command_line()
