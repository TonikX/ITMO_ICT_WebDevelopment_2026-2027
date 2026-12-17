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

    name = models.CharField(max_length=120)
    race = models.CharField(max_length=1, choices=RACES)
    level = models.IntegerField(default=0)
    profession = models.ForeignKey(
        Profession, on_delete=models.CASCADE, related_name='warriors', blank=True, null=True
    )
    skills = models.ManyToManyField(Skill, through='SkillOfWarrior', related_name='warriors')


class SkillOfWarrior(models.Model):
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name='abilities')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='abilities')
    level = models.IntegerField()

    class Meta:
        unique_together = ('warrior', 'skill')
