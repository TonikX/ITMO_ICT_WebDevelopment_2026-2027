"""WSGI-конфигурация проекта."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab3_project.settings')

application = get_wsgi_application()
