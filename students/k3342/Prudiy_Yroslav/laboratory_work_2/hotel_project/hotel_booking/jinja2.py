from django.templatetags.static import static
from django.urls import reverse
from jinja2 import Environment


def currency(value):
    if value is None:
        return "—"
    return f"{value:,.0f}".replace(",", " ")


def date_ru(value):
    if value is None:
        return "—"
    return value.strftime("%d.%m.%Y")


def environment(**options):
    env = Environment(**options)
    env.globals.update(
        {
            "static": static,
            "url": reverse,
        }
    )
    env.filters.update({"currency": currency, "date_ru": date_ru})
    return env
