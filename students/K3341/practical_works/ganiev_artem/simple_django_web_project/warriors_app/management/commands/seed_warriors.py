from django.core.management.base import BaseCommand
from django.db import transaction

from warriors_app.models import Profession, Skill, SkillOfWarrior, Warrior


class Command(BaseCommand):
    help = "Добавляет синтетический пример для GET-запросов из практики 3.2."

    @transaction.atomic
    def handle(self, *args, **options):
        profession, _ = Profession.objects.get_or_create(
            title="Учебный тестировщик", defaults={"description": "Синтетический пример"}
        )
        skill, _ = Skill.objects.get_or_create(title="Учебная проверка форм")
        warrior, _ = Warrior.objects.get_or_create(
            name="Учебный персонаж", profession=profession, defaults={"race": "s", "level": 2}
        )
        SkillOfWarrior.objects.get_or_create(warrior=warrior, skill=skill, defaults={"level": 4})
        self.stdout.write(f"Учебный персонаж: /api/warriors/{warrior.pk}/")
