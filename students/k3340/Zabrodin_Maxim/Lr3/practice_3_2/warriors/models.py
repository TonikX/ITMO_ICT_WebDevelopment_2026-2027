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
    RACE_CHOICES = [
        ("s", "student"),
        ("d", "developer"),
        ("t", "teamlead"),
    ]

    race = models.CharField(max_length=1, choices=RACE_CHOICES)
    name = models.CharField(max_length=120)
    level = models.IntegerField(default=0)
    profession = models.ForeignKey(
        Profession,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    skill = models.ManyToManyField(
        Skill,
        through="SkillOfWarrior",
        related_name="warriors",
    )

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    warrior = models.ForeignKey(
        Warrior,
        on_delete=models.CASCADE,
        related_name="skill_levels",
    )
    level = models.IntegerField()
