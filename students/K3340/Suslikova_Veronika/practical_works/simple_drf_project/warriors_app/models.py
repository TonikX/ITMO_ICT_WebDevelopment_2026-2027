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

    race = models.CharField(
        max_length=1,
        choices=RACE_TYPES,
        verbose_name="Раса",
    )
    name = models.CharField(max_length=120, verbose_name="Имя")
    level = models.IntegerField(default=0, verbose_name="Уровень")
    skill = models.ManyToManyField(
        Skill,
        through="SkillOfWarrior",
        related_name="warriors",
        verbose_name="Умения",
    )
    profession = models.ForeignKey(
        Profession,
        on_delete=models.CASCADE,
        related_name="warriors",
        blank=True,
        null=True,
        verbose_name="Профессия",
    )

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name="warrior_links",
        verbose_name="Умение",
    )
    warrior = models.ForeignKey(
        Warrior,
        on_delete=models.CASCADE,
        related_name="skill_links",
        verbose_name="Воин",
    )
    level = models.IntegerField(verbose_name="Уровень освоения умения")

    def __str__(self):
        return f"{self.warrior}: {self.skill} ({self.level})"
