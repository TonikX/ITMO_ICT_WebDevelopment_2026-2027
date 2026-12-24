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

    race = models.CharField(max_length=1, choices=Race.choices)
    name = models.CharField(max_length=120)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(Profession, null=True, blank=True, on_delete=models.SET_NULL)
    skills = models.ManyToManyField(Skill, through="WarriorSkill")


class WarriorSkill(models.Model):
    warrior = models.ForeignKey(Warrior, related_name="skill_levels", on_delete=models.CASCADE)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    level = models.PositiveIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=("warrior", "skill"), name="unique_warrior_skill")]
