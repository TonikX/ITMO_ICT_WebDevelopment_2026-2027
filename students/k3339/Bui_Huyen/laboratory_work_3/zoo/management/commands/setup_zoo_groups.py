from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group


class Command(BaseCommand):
    help = 'Создаёт группы Staff и Admin для ролевого доступа к API зоопарка.'

    def handle(self, *args, **options):
        for name in ('Staff', 'Admin'):
            group, created = Group.objects.get_or_create(name=name)
            status = 'создана' if created else 'уже существует'
            self.stdout.write(f'Группа {name}: {status}.')
