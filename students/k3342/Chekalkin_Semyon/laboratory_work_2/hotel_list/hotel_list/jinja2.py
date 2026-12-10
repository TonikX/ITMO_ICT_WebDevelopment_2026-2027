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
from django.utils.timezone import localdate, localtime
from jinja2 import Environment


def page_url(request, page):
    """Ссылка на страницу пагинации с СОХРАНЕНИЕМ текущих фильтров.
    Было: ?q=море&guests=2&page=1  ->  page_url(request, 3) = ?q=море&guests=2&page=3
    request.GET неизменяемый, поэтому делаем копию и меняем только page."""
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
        # Даты/время в часовом поясе TIME_ZONE (Москва), а не в UTC:
        # localtime(review.created_at).strftime(...), localdate().year
        'localtime': localtime,
        'localdate': localdate,
    })
    return env
