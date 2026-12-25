"""Фабрика окружения Jinja2 для клиентских шаблонов проекта."""
from django.urls import reverse
from jinja2 import Environment


def environment(**options):
    """Регистрирует глобальную функцию url() (Django reverse) и фильтр форматирования дат."""
    env = Environment(**options)
    env.globals["url"] = reverse
    env.filters["date"] = lambda value: value.strftime("%d.%m.%Y")
    return env
