from django.urls import reverse
from django.templatetags.static import static
from jinja2 import Environment


def environment(**options):
    env = Environment(**options)
    env.globals.update(url=lambda name, *args: reverse(name, args=args), static=static)
    return env
