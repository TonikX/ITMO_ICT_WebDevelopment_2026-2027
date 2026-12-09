from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from datetime import datetime
from jinja2 import Environment


def environment(**options):
    env = Environment(**options)

    def page_link(request, page):
        params = request.GET.copy()
        params["page"] = page
        return "?" + params.urlencode()

    env.globals.update(static=static, url=reverse, page_link=page_link)

    def date_ru(value):
        if not value:
            return "—"
        if isinstance(value, datetime):
            return timezone.localtime(value).strftime("%d.%m.%Y %H:%M")
        return value.strftime("%d.%m.%Y")

    env.filters["date_ru"] = date_ru
    return env
