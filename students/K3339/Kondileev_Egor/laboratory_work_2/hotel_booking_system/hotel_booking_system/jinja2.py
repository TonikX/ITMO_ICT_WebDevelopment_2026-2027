from jinja2 import Environment
from django.urls import reverse
from django.templatetags.static import static
from django.contrib.messages import get_messages
from django.utils import timezone

def environment(**options):
    env = Environment(**options)
    env.globals.update(url=reverse, static=static, messages=get_messages)
    env.filters["local_dt"] = lambda dt: timezone.localtime(dt).strftime("%d.%m.%Y %H:%M")
    return env
