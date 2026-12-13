from django.contrib.staticfiles.storage import staticfiles_storage
from django.urls import reverse
from django.utils import timezone
from jinja2 import Environment

def money(value):
    """12500 -> '12 500 ₽'"""
    if value is None:
        return '—'
    return f'{int(value):,}'.replace(',', ' ') + ' ₽'


def dfmt(value):
    """Дата -> 31.12.2026"""
    return value.strftime('%d.%m.%Y') if value else ''

def dtfmt(value):
    """Дата и время -> 31.12.2026 14:30 (в местном часовом поясе)."""
    if not value:
        return ''
    if timezone.is_aware(value):
        value = timezone.localtime(value)
    return value.strftime('%d.%m.%Y %H:%M')

def querystring(request, **kwargs):
    """Текущие GET-параметры с заменой/добавлением нужных (для пагинации)."""
    params = request.GET.copy()
    for key, val in kwargs.items():
        if val is None:
            params.pop(key, None)
        else:
            params[key] = val
    return params.urlencode()


def environment(**options):
    env = Environment(**options)
    env.globals.update({
        'static': staticfiles_storage.url,
        'url': reverse,
        'querystring': querystring,
    })
    env.filters['money'] = money
    env.filters['dfmt'] = dfmt
    env.filters['dtfmt'] = dtfmt
    return env