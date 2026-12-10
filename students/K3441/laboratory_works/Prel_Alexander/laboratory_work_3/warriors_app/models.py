from django.db import models
from django.core.validators import MinValueValidator


class Profession(models.Model):
    title = models.CharField("Название", max_length=120, unique=True)
    description = models.TextField("Описание")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField("Название навыка", max_length=120, unique=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title


class Warrior(models.Model):
    RACES = [("s", "student"), ("d", "developer"), ("t", "teamlead")]
    name = models.CharField("Имя", max_length=120)
    race = models.CharField("Раса", max_length=1, choices=RACES)
    level = models.PositiveIntegerField("Уровень", default=0)
    profession = models.ForeignKey(
        Profession, on_delete=models.SET_NULL, blank=True, null=True, related_name="warriors"
    )
    skills = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="abilities")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="masteries")
    level = models.PositiveIntegerField(
        "Уровень освоения", default=0, validators=[MinValueValidator(0)]
    )

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["warrior", "skill"], name="unique_warrior_skill")
        ]
