from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120, unique=True)
    description = models.TextField()

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField(max_length=120, unique=True)

    def __str__(self):
        return self.title


class Warrior(models.Model):
    class Race(models.TextChoices):
        STUDENT = "s", "Студент"
        DEVELOPER = "d", "Разработчик"
        TEAM_LEAD = "t", "Тимлид"

    name = models.CharField(max_length=120)
    race = models.CharField(max_length=1, choices=Race)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(
        Profession, related_name="warriors", on_delete=models.SET_NULL, null=True, blank=True
    )
    skills = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    warrior = models.ForeignKey(Warrior, related_name="abilities", on_delete=models.CASCADE)
    skill = models.ForeignKey(Skill, related_name="abilities", on_delete=models.CASCADE)
    level = models.PositiveIntegerField()

    class Meta:
        ordering = ["skill_id"]
        constraints = [
            models.UniqueConstraint(fields=["warrior", "skill"], name="unique_warrior_skill"),
        ]
