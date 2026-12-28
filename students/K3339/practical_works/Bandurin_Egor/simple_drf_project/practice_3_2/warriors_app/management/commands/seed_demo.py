from django.core.management.base import BaseCommand
from django.db import transaction

from warriors_app.models import Profession, Skill, SkillOfWarrior, Warrior


class Command(BaseCommand):
    help = "Заполнить пустую базу примерами воинов, профессий и навыков."

    @transaction.atomic
    def handle(self, *args, **options):
        if Warrior.objects.exists() or Skill.objects.exists() or Profession.objects.exists():
            self.stdout.write("В базе уже есть записи. Данные сохранены без изменений.")
            return

        backend = Profession.objects.create(title="Бэкенд-разработчик", description="Разработка API")
        analyst = Profession.objects.create(title="Аналитик", description="Анализ данных")
        python = Skill.objects.create(title="Python")
        sql = Skill.objects.create(title="SQL")
        git = Skill.objects.create(title="Git")
        anna = Warrior.objects.create(name="Анна", race="d", level=12, profession=backend)
        oleg = Warrior.objects.create(name="Олег", race="t", level=20, profession=analyst)
        Warrior.objects.create(name="Ирина", race="s", level=1)
        for warrior, skill, level in [(anna, python, 8), (anna, git, 5), (oleg, python, 6), (oleg, sql, 9)]:
            SkillOfWarrior.objects.create(warrior=warrior, skill=skill, level=level)
        self.stdout.write("Созданы 3 воина, 2 профессии, 3 навыка и 4 связи.")
