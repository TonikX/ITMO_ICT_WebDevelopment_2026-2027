from django.core.management.base import BaseCommand
from django.db import transaction
from warriors.models import Warrior, Profession, Skill, SkillOfWarrior
class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **kwargs):
        p,_ = Profession.objects.get_or_create(title='Программист',defaults={'description':'Разработка приложений'})
        q,_ = Profession.objects.get_or_create(title='Аналитик',defaults={'description':'Анализ данных'})
        s,_ = Skill.objects.get_or_create(title='Python')
        t,_ = Skill.objects.get_or_create(title='SQL')
        for name,race,level,prof in [('Алексей','s',10,p),('Мария','d',20,q),('Иван','t',30,p)]:
            warrior,_ = Warrior.objects.get_or_create(name=name,defaults={'race':race,'level':level,'profession':prof})
            for skill in [s,t]:
                SkillOfWarrior.objects.get_or_create(warrior=warrior,skill=skill,defaults={'level':level})
        self.stdout.write('Созданы учебные данные.')
