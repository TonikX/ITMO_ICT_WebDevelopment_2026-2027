from django.template.defaultfilters import date, truncatewords
from django.urls import reverse
from django.utils import timezone
from jinja2 import Environment
from tours.formatting import money


def environment(**options):
    env = Environment(**options)
    env.globals.update(url=lambda name, *args: reverse(name, args=args))
    env.filters.update(
        date=lambda value, fmt: date(timezone.template_localtime(value), fmt),
        money=money,
        truncatewords=truncatewords,
    )
    return env
