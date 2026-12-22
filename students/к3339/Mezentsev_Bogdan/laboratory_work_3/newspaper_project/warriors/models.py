from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()


class Skill(models.Model):
    title = models.CharField(max_length=120)


class Warrior(models.Model):
    RACES = [
        ("s", "student"),
        ("d", "developer"),
        ("t", "teamlead"),
    ]

    name = models.CharField(max_length=120)
    race = models.CharField(max_length=1, choices=RACES)
    level = models.PositiveIntegerField()
    profession = models.ForeignKey(Profession, on_delete=models.CASCADE)
    skills = models.ManyToManyField(Skill, through="SkillOfWarrior")


class SkillOfWarrior(models.Model):
    warrior = models.ForeignKey(
        Warrior, on_delete=models.CASCADE, related_name="skill_links"
    )
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    level = models.PositiveIntegerField()
