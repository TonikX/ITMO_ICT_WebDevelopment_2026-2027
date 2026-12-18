from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()


class Skill(models.Model):
    title = models.CharField(max_length=120, unique=True)


class Warrior(models.Model):
    race = models.CharField(max_length=1, choices=[
        ("s", "student"), ("d", "developer"), ("t", "teamlead")])
    name = models.CharField(max_length=120)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(Profession, related_name="warriors",
                                   on_delete=models.SET_NULL, blank=True, null=True)
    skill = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")


class SkillOfWarrior(models.Model):
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="masteries")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="masteries")
    level = models.PositiveIntegerField()

    class Meta:
        unique_together = [("warrior", "skill")]
