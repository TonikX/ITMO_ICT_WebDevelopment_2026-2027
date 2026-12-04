from django.db import models


class Warrior(models.Model):
    race_types = (
        ('s', 'student'),
        ('d', 'developer'),
        ('t', 'teamlead'),)

    race = models.CharField(max_length=1, choices=race_types)
    name = models.CharField(max_length=120)
    level = models.IntegerField(default=0)
    skill = models.ManyToManyField('Skill', through='SkillOfWarrior', related_name='warrior_skils')
    profession = models.ForeignKey('Profession', on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return self.name


class Profession(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField(max_length=120)

    def __str__(self):
        return self.title


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey('Skill', on_delete=models.CASCADE)
    warrior = models.ForeignKey('Warrior', on_delete=models.CASCADE)
    level = models.IntegerField()
