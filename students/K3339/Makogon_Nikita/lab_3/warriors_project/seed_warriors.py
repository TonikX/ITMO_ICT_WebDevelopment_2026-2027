from warriors_app.models import Profession, Skill, Warrior, SkillOfWarrior

SkillOfWarrior.objects.all().delete()
Warrior.objects.all().delete()
Profession.objects.all().delete()
Skill.objects.all().delete()

prof_backend = Profession.objects.create(title="Backend Developer", description="Разработка серверной части на Python/Django")
prof_frontend = Profession.objects.create(title="Frontend Developer", description="Разработка клиентских интерфейсов")

skill_py = Skill.objects.create(title="Python")
skill_drf = Skill.objects.create(title="Django REST Framework")
skill_sql = Skill.objects.create(title="PostgreSQL")
skill_js = Skill.objects.create(title="JavaScript")

w1 = Warrior.objects.create(race="s", name="Николай Леонтьев", level=20, profession=prof_backend)
w2 = Warrior.objects.create(race="d", name="Дмитрий Мартынов", level=66, profession=prof_backend)
w3 = Warrior.objects.create(race="t", name="Анна Соколова", level=80, profession=prof_frontend)

SkillOfWarrior.objects.create(warrior=w1, skill=skill_py, level=15)
SkillOfWarrior.objects.create(warrior=w1, skill=skill_sql, level=10)
SkillOfWarrior.objects.create(warrior=w2, skill=skill_py, level=50)
SkillOfWarrior.objects.create(warrior=w2, skill=skill_drf, level=45)
SkillOfWarrior.objects.create(warrior=w3, skill=skill_js, level=70)

print("Тестовые данные созданы:", list(Warrior.objects.all()))