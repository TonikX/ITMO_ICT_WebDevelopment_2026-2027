import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'warriors_project.settings')
django.setup()

from warriors_app.models import Warrior, Profession, Skill, SkillOfWarrior

dev, _ = Profession.objects.get_or_create(title='Разработчик', defaults={'description': 'Пишет код'})
lead, _ = Profession.objects.get_or_create(title='Тимлид', defaults={'description': 'Руководит командой'})

java, _ = Skill.objects.get_or_create(title='Java programming')
hack, _ = Skill.objects.get_or_create(title='Взлом компьютера')
game, _ = Skill.objects.get_or_create(title='Умение играть во все подряд')

w1, _ = Warrior.objects.get_or_create(name='Николай Леонтьев', defaults=dict(race='s', level=20, profession=dev))
w2, _ = Warrior.objects.get_or_create(name='Дмитрий Мартынов', defaults=dict(race='t', level=66, profession=lead))
w3, _ = Warrior.objects.get_or_create(name='Никита Михайловский', defaults=dict(race='s', level=15))

SkillOfWarrior.objects.get_or_create(warrior=w1, skill=hack, defaults={'level': 15})
SkillOfWarrior.objects.get_or_create(warrior=w1, skill=java, defaults={'level': 30})
SkillOfWarrior.objects.get_or_create(warrior=w3, skill=game, defaults={'level': 12})

print('Воинов:', Warrior.objects.count(), '| профессий:', Profession.objects.count(), '| умений:', Skill.objects.count())