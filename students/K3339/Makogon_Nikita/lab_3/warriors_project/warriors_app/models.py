from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField(max_length=120, verbose_name="Наименование")

    def __str__(self):
        return self.title


class Warrior(models.Model):
    RACE_TYPES = (
        ("s", "student"),
        ("d", "developer"),
        ("t", "teamlead"),
    )
    race = models.CharField(max_length=1, choices=RACE_TYPES, verbose_name="Раса")
    name = models.CharField(max_length=120, verbose_name="Имя")
    level = models.IntegerField(verbose_name="Уровень", default=0)
    skill = models.ManyToManyField(
        Skill,
        verbose_name="Умения",
        through="SkillOfWarrior",
        related_name="warrior_skills",
    )
    profession = models.ForeignKey(
        Profession,
        on_delete=models.CASCADE,
        verbose_name="Профессия",
        related_name="warriors",
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(Skill, verbose_name="Умение", on_delete=models.CASCADE)
    warrior = models.ForeignKey(
        Warrior,
        verbose_name="Воин",
        related_name="warrior_skill",
        on_delete=models.CASCADE,
    )
    level = models.IntegerField(verbose_name="Уровень освоения умения", default=0)

    def __str__(self):
        return f"{self.warrior} — {self.skill} ({self.level})"