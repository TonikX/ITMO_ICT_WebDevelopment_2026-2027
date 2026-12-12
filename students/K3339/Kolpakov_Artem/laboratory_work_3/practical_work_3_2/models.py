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
    RACE_TYPES = [("s", "student"), ("d", "developer"), ("t", "teamlead")]
    race = models.CharField(max_length=1, choices=RACE_TYPES)
    name = models.CharField(max_length=120)
    level = models.PositiveIntegerField(default=0)
    skill = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")
    profession = models.ForeignKey(
        Profession, on_delete=models.SET_NULL, null=True, blank=True, related_name="warriors",
    )

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="warrior_skills")
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="warrior_skills")
    level = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["skill", "warrior"], name="unique_warrior_skill")]
