"""Seed examples for manually exercising the practice 3.2 endpoints."""

from django.core.management.base import BaseCommand
from django.db import transaction

from warriors.models import Profession, Skill, SkillOfWarrior, Warrior


class Command(BaseCommand):
    """Create two professions, three warriors and skill proficiency links."""

    help = "Заполнить API учебными воинами, профессиями и навыками."

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        profession, _ = Profession.objects.get_or_create(
            title="Программист", defaults={"description": "Разработка программ"}
        )
        skill, _ = Skill.objects.get_or_create(title="Python")
        second_skill, _ = Skill.objects.get_or_create(title="SQL")
        leader, _ = Profession.objects.get_or_create(
            title="Руководитель", defaults={"description": "Управление командой"}
        )
        for name, race, level, job in [
            ("Алексей", "s", 10, profession),
            ("Анна", "d", 20, profession),
            ("Мария", "t", 30, leader),
        ]:
            warrior, _ = Warrior.objects.get_or_create(
                name=name, defaults={"race": race, "level": level, "profession": job}
            )
            for current_skill in [skill, second_skill]:
                SkillOfWarrior.objects.get_or_create(
                    warrior=warrior, skill=current_skill, defaults={"level": level}
                )
        self.stdout.write("Учебные воины, профессии и навыки созданы.")
