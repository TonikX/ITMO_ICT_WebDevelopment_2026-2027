from django.template.utils import get_app_template_dirs
from django.templatetags.static import static
from django.urls import reverse
from jinja2 import ChoiceLoader, Environment, FileSystemLoader


def environment(**options):
    template_dirs = [str(path) for path in get_app_template_dirs("templates")]
    options["loader"] = ChoiceLoader(
        [options["loader"], FileSystemLoader(template_dirs)]
    )
    env = Environment(**options)
    env.globals.update({"static": static, "url": reverse})
    return env
