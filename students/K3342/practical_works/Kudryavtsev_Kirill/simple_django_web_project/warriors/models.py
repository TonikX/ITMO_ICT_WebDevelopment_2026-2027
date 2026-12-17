from django.db import models
from django.db.models import Q


class Profession(models.Model):
    title = models.CharField(max_length=80, unique=True)

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField(max_length=80, unique=True)

    def __str__(self):
        return self.title


class Warrior(models.Model):
    RACES = [('s', 'student'), ('d', 'developer'), ('t', 'teamlead')]
    name = models.CharField(max_length=120)
    race = models.CharField(max_length=1, choices=RACES)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(Profession, on_delete=models.PROTECT, related_name='warriors')
    skills = models.ManyToManyField(Skill, through='WarriorSkill', related_name='warriors')

    class Meta:
        constraints = [models.CheckConstraint(check=Q(level__lte=100), name='warrior_level_max_100')]

    def __str__(self):
        return self.name


class WarriorSkill(models.Model):
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name='skill_links')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='warrior_links')
    level = models.PositiveSmallIntegerField(default=1)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['warrior', 'skill'], name='unique_warrior_skill')]

    def __str__(self):
        return f'{self.warrior}: {self.skill}'
