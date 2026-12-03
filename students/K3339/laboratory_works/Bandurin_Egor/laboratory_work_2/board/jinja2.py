from django.contrib.messages import get_messages
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from jinja2 import Environment


def url(name, *args, **kwargs):
    return reverse(name, args=args or None, kwargs=kwargs or None)


def date_format(value, pattern="%d.%m.%Y, %H:%M"):
    return timezone.localtime(value).strftime(pattern) if value else ""


def page_url(request, number):
    query = request.GET.copy()
    query["page"] = number
    return "?" + query.urlencode()


def environment(**options):
    env = Environment(**options)
    env.globals.update(static=static, url=url, get_messages=get_messages, page_url=page_url)
    env.filters["datefmt"] = date_format
    return env
