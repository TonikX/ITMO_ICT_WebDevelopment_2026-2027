from jinja2 import Environment
from django.templatetags.static import static
from django.urls import reverse


def environment(**options):
    env = Environment(**options)

    def url(view_name, *args, **kwargs):
        return reverse(view_name, args=args or None, kwargs=kwargs or None)

    env.globals.update({
        'static': static,
        'url': url,
    })

    return env