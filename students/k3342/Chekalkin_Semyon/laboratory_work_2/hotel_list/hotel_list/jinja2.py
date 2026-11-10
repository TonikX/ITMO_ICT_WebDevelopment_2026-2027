"""
Окружение Jinja2 для шаблонов сайта.

В Jinja2 нет тегов {% url %} и {% static %}, поэтому нужные функции
кладём в env.globals, и в шаблонах они вызываются как обычные функции:
    {{ url('hotel_detail', args=[hotel.pk]) }}
    {{ static('css/style.css') }}
CSRF-токен в формах: {{ csrf_input }} (Django передаёт его сам),
текущий пользователь: {{ request.user }}.
"""
from django.contrib.messages import get_messages
from django.templatetags.static import static
from django.urls import reverse
from jinja2 import Environment


def environment(**options):
    env = Environment(**options)
    env.globals.update({
        'static': static,
        'url': reverse,
        'get_messages': get_messages,
    })
    return env
