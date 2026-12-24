from django.core.management.base import BaseCommand
from warriors_app.models import Profession, Skill, Warrior, SkillOfWarrior


class Command(BaseCommand):
    def handle(self, *args, **options):
        dev, _ = Profession.objects.get_or_create(title='Разработчик', defaults={'description': 'Пишет код'})
        tester, _ = Profession.objects.get_or_create(title='Тестировщик', defaults={'description': 'Проверяет приложение'})
        python, _ = Skill.objects.get_or_create(title='Python')
        sql, _ = Skill.objects.get_or_create(title='SQL')
        git, _ = Skill.objects.get_or_create(title='Git')
        for name, race, level, profession, skills in [
            ('Олег', 'd', 12, dev, [(python, 10), (sql, 7)]),
            ('Анна', 's', 5, tester, [(sql, 4), (git, 5)]),
            ('Илья', 't', 20, dev, [(python, 18), (git, 14)]),
        ]:
            warrior, _ = Warrior.objects.get_or_create(name=name, defaults={
                'race': race, 'level': level, 'profession': profession
            })
            for skill, score in skills:
                SkillOfWarrior.objects.get_or_create(warrior=warrior, skill=skill, defaults={'level': score})
        self.stdout.write('Данные добавлены')
