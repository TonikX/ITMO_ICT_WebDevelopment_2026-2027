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
    RACES = [("s", "student"), ("d", "developer"), ("t", "teamlead")]
    race = models.CharField(max_length=1, choices=RACES)
    name = models.CharField(max_length=120)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(
        Profession, null=True, blank=True, on_delete=models.SET_NULL, related_name="warriors"
    )
    skill = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="masteries")
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="masteries")
    level = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["skill", "warrior"], name="unique_warrior_skill")]
