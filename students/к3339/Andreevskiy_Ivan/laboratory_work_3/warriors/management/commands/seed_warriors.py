from django.core.management.base import BaseCommand
from django.db import transaction

from warriors.models import Profession, Skill, SkillOfWarrior, Warrior


class Command(BaseCommand):
    help = "Учебные данные практики 3.2, повторный запуск не создаёт дубликаты"

    @transaction.atomic
    def handle(self, *args, **options):
        profession, _ = Profession.objects.get_or_create(
            title="Разработчик", defaults={"description": "Разработка веб-приложений"}
        )
        skills = [Skill.objects.get_or_create(title=name)[0] for name in ["Python", "Django ORM", "REST API"]]
        for i, name in enumerate(["Иван", "Анна", "Олег"]):
            warrior, _ = Warrior.objects.get_or_create(
                name=name, defaults={"race": "d", "level": 10 + i, "profession": profession}
            )
            for skill in skills[: i + 1]:
                SkillOfWarrior.objects.get_or_create(warrior=warrior, skill=skill, defaults={"level": 5 + i})
        self.stdout.write(
            self.style.SUCCESS("Практика 3.2: 3 воина, 3 навыка, профессия и уровни освоения готовы.")
        )
