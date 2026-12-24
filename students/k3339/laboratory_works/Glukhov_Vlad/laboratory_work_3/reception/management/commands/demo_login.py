import secrets

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError

from reception.models import Room


class Command(BaseCommand):
    help = "Подготавливает локальную демобазу и создаёт учётную запись для показа."

    def handle(self, *args, **kwargs):
        db = settings.DATABASES["default"]
        local_pg = (
            db["ENGINE"] == "django.db.backends.postgresql"
            and db["HOST"] == "127.0.0.1" and str(db["PORT"]) == "55432"
            and db["NAME"] == "coursework" and db["USER"] == "coursework"
        )
        if not settings.DEBUG or not (db["ENGINE"] == "django.db.backends.sqlite3" or local_pg):
            raise CommandError("Команда доступна только в учебной базе с DEBUG.")
        if not Room.objects.exists():
            call_command("seed_demo")
        username = "demo_" + secrets.token_hex(4)
        password = secrets.token_urlsafe(10)
        get_user_model().objects.create_user(
            username=username, password=password, is_staff=True,
            first_name="Влад", last_name="Глухов",
        )
        self.stdout.write(f"\nЛогин: {username}\nПароль: {password}\n")
