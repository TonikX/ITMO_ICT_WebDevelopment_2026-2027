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
        STUDENT = "s", "student"
        DEVELOPER = "d", "developer"
        TEAMLEAD = "t", "teamlead"

    race = models.CharField(max_length=1, choices=Race.choices)
    name = models.CharField(max_length=120)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(
        Profession, on_delete=models.CASCADE, null=True, blank=True, related_name="warriors",
    )
    skills = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="skill_links")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="warrior_links")
    level = models.PositiveIntegerField()

    class Meta:
        ordering = ["skill_id"]
        constraints = [
            models.UniqueConstraint(fields=["warrior", "skill"], name="unique_warrior_skill"),
        ]
