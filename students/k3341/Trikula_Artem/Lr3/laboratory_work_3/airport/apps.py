"""Подключение расширений OpenAPI при загрузке приложения"""

from importlib import import_module

from django.apps import AppConfig


class AirportConfig(AppConfig):
    """Конфигурация приложения аэропорта"""

    name = "airport"

    def ready(self):
        """Регистрирует расширения схемы для представлений Djoser"""
        import_module("airport.openapi")
