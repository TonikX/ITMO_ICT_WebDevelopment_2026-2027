from django.db import models


class Profession(models.Model):
    title = models.CharField("Название", max_length=120)
    description = models.TextField("Описание")

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField("Наименование", max_length=120)

    def __str__(self):
        return self.title


class Warrior(models.Model):
    RACES = [("s", "student"), ("d", "developer"), ("t", "teamlead")]

    race = models.CharField("Раса", max_length=1, choices=RACES)
    name = models.CharField("Имя", max_length=120)
    level = models.IntegerField("Уровень", default=0)
    skill = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors", verbose_name="Умения")
    profession = models.ForeignKey(
        Profession, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Профессия"
    )

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, verbose_name="Умение")
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, verbose_name="Воин")
    level = models.IntegerField("Уровень освоения умения")
