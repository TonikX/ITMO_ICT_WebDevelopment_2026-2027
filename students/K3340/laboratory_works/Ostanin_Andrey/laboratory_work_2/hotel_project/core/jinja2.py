from jinja2 import Environment
from django.urls import reverse
from django.templatetags.static import static

def environment(**options):
    env = Environment(**options)
    env.globals.update({
        'static': static,
        'url': lambda name, *args, **kwargs: reverse(name, args=args, kwargs=kwargs),
    })
    return env