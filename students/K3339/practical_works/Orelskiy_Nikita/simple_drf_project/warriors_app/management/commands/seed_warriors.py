from typing import Any

from django.core.management.base import BaseCommand

from warriors_app.models import Profession, Skill, SkillOfWarrior, Warrior


class Command(BaseCommand):
    def handle(self, *args: Any, **options: Any) -> None:
        rows = [
            ("Анна", "s", 2, "Стажер", "Готовит страницы", "HTML", 3),
            ("Павел", "d", 5, "Разработчик", "Пишет серверный код", "Python", 4),
            ("Дарья", "t", 8, "Руководитель", "Проверяет изменения", "Python", 7),
        ]
        for name, race, level, title, description, ability, score in rows:
            profession, _ = Profession.objects.get_or_create(
                title=title, defaults={"description": description}
            )
            skill, _ = Skill.objects.get_or_create(title=ability)
            warrior, _ = Warrior.objects.get_or_create(
                name=name, race=race, profession=profession, defaults={"level": level}
            )
            SkillOfWarrior.objects.get_or_create(
                warrior=warrior, skill=skill, defaults={"level": score}
            )
        self.stdout.write(f"Воинов в базе {Warrior.objects.count()}")
