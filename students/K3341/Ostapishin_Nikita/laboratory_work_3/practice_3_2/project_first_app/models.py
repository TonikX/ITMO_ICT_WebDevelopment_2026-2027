from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.title


class Warrior(models.Model):
    name = models.CharField(max_length=100)
    race = models.CharField(max_length=50)
    level = models.PositiveIntegerField(default=1)
    profession = models.ForeignKey(
        Profession, on_delete=models.PROTECT, related_name="warriors"
    )
    skills = models.ManyToManyField(
        Skill, through="SkillOfWarrior", related_name="warriors"
    )


class SkillOfWarrior(models.Model):
    warrior = models.ForeignKey(
        Warrior, on_delete=models.CASCADE, related_name="skill_levels"
    )
    skill = models.ForeignKey(
        Skill, on_delete=models.CASCADE, related_name="skill_levels"
    )
    level = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["warrior", "skill"], name="warrior_skill_unique"
            )
        ]
