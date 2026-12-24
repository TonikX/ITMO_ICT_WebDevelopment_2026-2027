"""Отдельный запуск моделей практики 2.1, использующих свой класс User."""
import sys
from pathlib import Path
from django.conf import settings
from django.core.management import execute_from_command_line

if __name__ == "__main__":
    settings.configure(
        SECRET_KEY="local-practice-only",
        INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "project_first_app"],
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3",
                               "NAME": Path(__file__).parent / "practice.sqlite3"}},
        AUTH_USER_MODEL="project_first_app.User",
        DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
    )
    execute_from_command_line(sys.argv)
