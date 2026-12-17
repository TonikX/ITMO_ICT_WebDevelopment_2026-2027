from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from jinja2 import Environment


def environment(**options):
    env = Environment(**options)
    env.globals.update(static=static, url=reverse)
    env.filters["datetimeformat"] = lambda value: timezone.localtime(value).strftime("%d.%m.%Y %H:%M")
    return env
