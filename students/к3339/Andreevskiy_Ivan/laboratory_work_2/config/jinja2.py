from django.templatetags.static import static
from django.template.defaultfilters import date as django_date
from django.urls import reverse
from django.utils import timezone
from jinja2 import Environment


def format_date(value, pattern='d.m.Y'):
    if not value:
        return '—'
    if hasattr(value, 'hour') and timezone.is_aware(value):
        value = timezone.localtime(value)
    return django_date(value, pattern)


def environment(**options):
    env = Environment(**options)
    env.globals.update(url=lambda name, *args, **kwargs: reverse(name, args=args, kwargs=kwargs), static=static)
    env.filters['date'] = format_date
    return env
