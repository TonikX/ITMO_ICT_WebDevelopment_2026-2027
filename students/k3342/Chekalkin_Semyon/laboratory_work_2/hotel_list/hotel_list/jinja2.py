from django.contrib.messages import get_messages
from django.templatetags.static import static
from django.urls import reverse
from django.utils.timezone import localdate, localtime
from jinja2 import Environment


def page_url(request, page):
    params = request.GET.copy()
    params['page'] = page
    return '?' + params.urlencode()


def environment(**options):
    env = Environment(**options)
    env.globals.update({
        'static': static,
        'url': reverse,
        'get_messages': get_messages,
        'page_url': page_url,
        'localtime': localtime,
        'localdate': localdate,
    })
    return env
