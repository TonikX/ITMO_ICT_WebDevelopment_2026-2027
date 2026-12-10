from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()


class Skill(models.Model):
    title = models.CharField(max_length=120)

    def __str__(self):
        return self.title


class Warrior(models.Model):
    class Race(models.TextChoices):
        STUDENT = "s", "student"
        DEVELOPER = "d", "developer"
        TEAMLEAD = "t", "teamlead"

    race = models.CharField(max_length=1, choices=Race.choices)
    name = models.CharField(max_length=120)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(
        Profession,
        blank=True,
        null=True,
        on_delete=models.CASCADE,
        related_name="warriors",
    )
    skills = models.ManyToManyField(
        Skill, through="WarriorSkill", related_name="warriors"
    )


class WarriorSkill(models.Model):
    warrior = models.ForeignKey(
        Warrior, on_delete=models.CASCADE, related_name="skill_levels"
    )
    skill = models.ForeignKey(
        Skill, on_delete=models.CASCADE, related_name="warrior_levels"
    )
    level = models.PositiveIntegerField()

    class Meta:
        ordering = ["skill_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["warrior", "skill"], name="unique_warrior_skill"
            )
        ]
