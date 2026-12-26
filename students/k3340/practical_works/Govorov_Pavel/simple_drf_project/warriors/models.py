from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()


class Skill(models.Model):
    title = models.CharField(max_length=120)


class Warrior(models.Model):
    name = models.CharField(max_length=120)
    race = models.CharField(
        max_length=1, choices=[("s", "student"), ("d", "developer"), ("t", "teamlead")]
    )
    level = models.IntegerField(default=0)
    profession = models.ForeignKey(
        Profession, models.SET_NULL, null=True, blank=True, related_name="warriors"
    )
    skills = models.ManyToManyField(Skill, through="WarriorSkill", related_name="warriors")


class WarriorSkill(models.Model):
    warrior = models.ForeignKey(Warrior, models.CASCADE, related_name="skill_levels")
    skill = models.ForeignKey(Skill, models.CASCADE)
    level = models.IntegerField()

    class Meta:
        unique_together = (("warrior", "skill"),)
