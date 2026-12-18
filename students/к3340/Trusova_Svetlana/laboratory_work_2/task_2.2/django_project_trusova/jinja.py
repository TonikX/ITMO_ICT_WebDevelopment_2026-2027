from django.contrib.messages import get_messages
from django.templatetags.static import static
from django.urls import reverse
from django.utils import formats
from django.utils.timezone import localtime
from jinja2 import Environment


def format_date(value, pattern="d.m.Y"):
    return formats.date_format(value, pattern)


def format_datetime(value):
    return formats.date_format(localtime(value), "d.m.Y H:i")


def environment(**options):
    env = Environment(**options)
    env.globals.update(static=static, url=reverse, get_messages=get_messages)
    env.filters.update(date_ru=format_date, datetime_ru=format_datetime)
    return env
