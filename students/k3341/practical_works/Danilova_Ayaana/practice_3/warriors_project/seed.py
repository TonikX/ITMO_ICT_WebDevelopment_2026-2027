from django.db import transaction

from warriors_app.models import Profession, Skill, SkillOfWarrior, Warrior


with transaction.atomic():
    profession, _ = Profession.objects.get_or_create(
        title="Backend developer",
        defaults={"description": "Develops server-side applications."},
    )
    python, _ = Skill.objects.get_or_create(title="Python")
    sql, _ = Skill.objects.get_or_create(title="SQL")
    alex, _ = Warrior.objects.get_or_create(
        name="Alex", defaults={"race": "d", "level": 4, "profession": profession},
    )
    sam, _ = Warrior.objects.get_or_create(
        name="Sam", defaults={"race": "s", "level": 1},
    )
    SkillOfWarrior.objects.get_or_create(
        warrior=alex, skill=python, defaults={"level": 3},
    )
    SkillOfWarrior.objects.get_or_create(
        warrior=sam, skill=sql, defaults={"level": 1},
    )

print(f"Demo warriors: Alex={alex.pk}, Sam={sam.pk}")
