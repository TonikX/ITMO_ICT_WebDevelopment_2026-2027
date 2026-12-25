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
    RACES = [('s', 'student'), ('d', 'developer'), ('t', 'teamlead')]
    race = models.CharField(max_length=1, choices=RACES)
    name = models.CharField(max_length=120)
    level = models.IntegerField(default=0)
    skill = models.ManyToManyField('Skill', through='SkillOfWarrior', related_name='warriors')
    profession = models.ForeignKey('Profession', on_delete=models.CASCADE, related_name='warriors', blank=True, null=True)

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey('Skill', on_delete=models.CASCADE, related_name='warrior_skills')
    warrior = models.ForeignKey('Warrior', on_delete=models.CASCADE, related_name='warrior_skills')
    level = models.IntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=['skill', 'warrior'], name='practice_unique_warrior_skill')]
