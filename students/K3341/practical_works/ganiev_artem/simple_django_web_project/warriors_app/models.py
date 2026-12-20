from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)


class Skill(models.Model):
    title = models.CharField(max_length=120, unique=True)


class Warrior(models.Model):
    race = models.CharField(
        max_length=1, choices=[("s", "student"), ("d", "developer"), ("t", "teamlead")]
    )
    name = models.CharField(max_length=120)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(
        Profession, on_delete=models.CASCADE, null=True, blank=True, related_name="warriors"
    )
    skills = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="assignments")
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="skill_levels")
    level = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["warrior", "skill"], name="unique_warrior_skill"),
        ]
