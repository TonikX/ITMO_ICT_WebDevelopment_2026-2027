from django.core.management.base import BaseCommand
from django.db import transaction
from project_first_app.models import User
from api_common.practice_data import seed_practice
from warriors_app.models import Profession, Skill, Warrior, SkillOfWarrior
from hotel_api.demo_data import seed_hotel


class Command(BaseCommand):
    help = "Создать локальные учебные аккаунты и данные практик ЛР3"

    @transaction.atomic
    def handle(self, *args, **kwargs):
        for username, password, is_admin in [
            ("admin", "DemoAdmin!2026", True),
            ("student", "DemoStudent!2026", False),
        ]:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": "Администратор" if is_admin else "Студент",
                    "last_name": "Демо",
                    "is_staff": is_admin,
                    "is_superuser": is_admin,
                },
            )
            if created:
                user.set_password(password)
                user.save()
        seed_practice()
        developer, _ = Profession.objects.get_or_create(
            title="Разработчик", defaults={"description": "Разрабатывает приложения"}
        )
        analyst, _ = Profession.objects.get_or_create(
            title="Аналитик", defaults={"description": "Исследует данные"}
        )
        skills = [
            Skill.objects.get_or_create(title=title)[0]
            for title in ["Python", "SQL", "Командная работа"]
        ]
        for i, (name, race, profession) in enumerate(
            [
                ("Алексей Учебный", "s", developer),
                ("Мария Примерова", "d", analyst),
                ("Олег Макетов", "t", developer),
            ]
        ):
            warrior, _ = Warrior.objects.get_or_create(
                name=name, defaults={"race": race, "level": 10 + i * 5, "profession": profession}
            )
            for skill in skills[: i + 1]:
                SkillOfWarrior.objects.get_or_create(
                    warrior=warrior, skill=skill, defaults={"level": 5 + i * 3}
                )
        self.stdout.write(
            self.style.SUCCESS(
                "Практики: 7 новых владельцев, 6 машин, 14 владений; воины, профессии и навыки."
            )
        )
        self.stdout.write("Гостиница: {}".format(seed_hotel()))
        self.stdout.write("Учебный вход: admin / DemoAdmin!2026; student / DemoStudent!2026")
