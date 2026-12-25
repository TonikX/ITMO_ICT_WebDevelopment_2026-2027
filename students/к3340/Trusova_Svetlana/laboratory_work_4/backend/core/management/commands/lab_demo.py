from secrets import token_urlsafe
from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from core.models import StudyGroup


class Command(BaseCommand):
    help = "Подготовить локальную демонстрацию ЛР4"

    @transaction.atomic
    def handle(self, **options):
        if connection.vendor != "sqlite":
            raise CommandError("Деморежим доступен только на SQLite.")
        if not StudyGroup.objects.exists():
            call_command("demo")
        for role in ("dean", "dispatcher"):
            login = role + "_demo"
            if User.objects.filter(username=login).exists():
                self.stdout.write(f"{login} уже создан. Пароль не изменён.")
                continue
            password = token_urlsafe(12)
            User.objects.create_user(login, password=password)
            call_command("set_role", login, role)
            self.stdout.write(f"{login}   {password}")
