from warriors_app.models import Warrior, Profession, Skill, SkillOfWarrior

developer, _ = Profession.objects.get_or_create(title='Программист', description='Разработка программного обеспечения')
tester, _ = Profession.objects.get_or_create(title='Тестировщик', description='Тестирование программ')

python, _ = Skill.objects.get_or_create(title='Python')
sql, _ = Skill.objects.get_or_create(title='SQL')
java, _ = Skill.objects.get_or_create(title='Java')

warrior1, _ = Warrior.objects.get_or_create(name='Дмитрий', race='d', level=20, profession=developer)
warrior2, _ = Warrior.objects.get_or_create(name='Александр', race='s', level=10, profession=tester)
warrior3, _ = Warrior.objects.get_or_create(name='Максим', race='t', level=30, profession=developer)

SkillOfWarrior.objects.get_or_create(warrior=warrior1, skill=python, defaults={'level': 20})
SkillOfWarrior.objects.get_or_create(warrior=warrior1, skill=sql, defaults={'level': 15})
SkillOfWarrior.objects.get_or_create(warrior=warrior2, skill=sql, defaults={'level': 10})
SkillOfWarrior.objects.get_or_create(warrior=warrior3, skill=python, defaults={'level': 30})
SkillOfWarrior.objects.get_or_create(warrior=warrior3, skill=java, defaults={'level': 25})

print('Warriors:', Warrior.objects.count())
print('Professions:', Profession.objects.count())
print('Skills:', Skill.objects.count())
print('Relations:', SkillOfWarrior.objects.count())
