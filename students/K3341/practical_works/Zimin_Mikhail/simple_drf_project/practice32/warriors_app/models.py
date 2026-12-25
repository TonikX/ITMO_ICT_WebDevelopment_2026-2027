from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField(max_length=120)

    def __str__(self):
        return self.title


class Warrior(models.Model):
    class Race(models.TextChoices):
        STUDENT = "s", "Student"
        DEVELOPER = "d", "Developer"
        TEAMLEAD = "t", "Team lead"

    name = models.CharField(max_length=120)
    race = models.CharField(max_length=1, choices=Race.choices)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(
        Profession, on_delete=models.SET_NULL, blank=True, null=True, related_name="warriors"
    )
    skills = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="skill_levels")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="warrior_levels")
    level = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["warrior", "skill"], name="unique_warrior_skill")
        ]
