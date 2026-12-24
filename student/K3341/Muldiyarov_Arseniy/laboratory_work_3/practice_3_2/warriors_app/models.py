from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120, unique=True)
    description = models.TextField()

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField(max_length=120, unique=True)

    def __str__(self):
        return self.title


class Warrior(models.Model):
    RACES = [('s', 'student'), ('d', 'developer'), ('t', 'teamlead')]
    race = models.CharField(max_length=1, choices=RACES)
    name = models.CharField(max_length=120)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(Profession, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name='warriors')
    skill = models.ManyToManyField(Skill, through='SkillOfWarrior', related_name='warriors')

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name='skill_links')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='warrior_links')
    level = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['warrior', 'skill'], name='unique_warrior_skill')
        ]
