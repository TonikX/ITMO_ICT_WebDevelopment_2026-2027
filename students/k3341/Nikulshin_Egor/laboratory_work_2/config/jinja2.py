from jinja2 import Environment
from django.urls import reverse
from django.templatetags.static import static


def environment(**options):
    env = Environment(**options)

    def url(view_name, **kwargs):
        return reverse(view_name, kwargs=kwargs or None)

    env.globals.update(
        url=url,
        static=static
    )

    return env