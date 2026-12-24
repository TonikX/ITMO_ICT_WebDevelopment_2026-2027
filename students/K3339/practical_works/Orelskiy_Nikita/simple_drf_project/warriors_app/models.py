from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120, unique=True)
    description = models.TextField()

    def __str__(self) -> str:
        return self.title


class Skill(models.Model):
    title = models.CharField(max_length=120, unique=True)

    def __str__(self) -> str:
        return self.title


class Warrior(models.Model):
    RACES = [("s", "student"), ("d", "developer"), ("t", "teamlead")]
    name = models.CharField(max_length=120)
    race = models.CharField(max_length=1, choices=RACES)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(
        Profession, null=True, blank=True, on_delete=models.SET_NULL
    )
    skill = models.ManyToManyField(
        Skill, through="SkillOfWarrior", related_name="warriors"
    )

    def __str__(self) -> str:
        return self.name


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    warrior = models.ForeignKey(
        Warrior, related_name="abilities", on_delete=models.CASCADE
    )
    level = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["warrior", "skill"], name="one_skill_per_warrior"
            )
        ]
