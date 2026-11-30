from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title


class Warrior(models.Model):
    RACE_CHOICES = [
        ('s', 'Human'),
        ('d', 'Elf'),
        ('t', 'Dwarf'),
    ]

    race = models.CharField(max_length=1, choices=RACE_CHOICES)
    name = models.CharField(max_length=100)
    level = models.IntegerField(default=1)
    skills = models.ManyToManyField(
        Skill,
        through='SkillOfWarrior'
    )
    profession = models.ForeignKey(
        Profession,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE)
    level = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.warrior} - {self.skill}"