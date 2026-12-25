from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120, unique=True)
    description = models.TextField()


class Skill(models.Model):
    title = models.CharField(max_length=120, unique=True)


class Warrior(models.Model):
    class Race(models.TextChoices):
        STUDENT = "s", "student"
        DEVELOPER = "d", "developer"
        TEAMLEAD = "t", "teamlead"

    name = models.CharField(max_length=120)
    race = models.CharField(max_length=1, choices=Race.choices)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(Profession, on_delete=models.SET_NULL, null=True, blank=True, related_name="warriors")
    skills = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")


class SkillOfWarrior(models.Model):
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="skill_levels")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="warrior_levels")
    level = models.PositiveIntegerField()

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["warrior", "skill"], name="unique_warrior_skill"),
        ]
