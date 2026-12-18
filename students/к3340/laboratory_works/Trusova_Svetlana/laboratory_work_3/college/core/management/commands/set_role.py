from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = "Назначить сотруднику роль по имени пользователя"

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument("role", choices=["dean", "dispatcher", "none"])

    @transaction.atomic
    def handle(self, username, role, **options):
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise CommandError("Сначала зарегистрируйте пользователя.")
        user.groups.remove(*Group.objects.filter(name__in=["dean", "dispatcher"]))
        if role != "none":
            user.groups.add(Group.objects.get_or_create(name=role)[0])
        self.stdout.write(f"{username}: {role}")
