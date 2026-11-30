"""Training domain from practice 3.2, with explicit skill proficiency."""

from django.db import models


class Profession(models.Model):
    """A warrior's optional profession."""

    title = models.CharField(max_length=120)
    description = models.TextField()

    class Meta:
        ordering = ["pk"]

    def __str__(self) -> str:
        return self.title


class Skill(models.Model):
    """A reusable skill in the training catalog."""

    title = models.CharField(max_length=120)

    class Meta:
        ordering = ["pk"]

    def __str__(self) -> str:
        return self.title


class Warrior(models.Model):
    """A warrior with a profession and skills attached through proficiency."""

    class Race(models.TextChoices):
        STUDENT = "s", "student"
        DEVELOPER = "d", "developer"
        TEAMLEAD = "t", "teamlead"

    race = models.CharField(max_length=1, choices=Race.choices)
    name = models.CharField(max_length=120)
    level = models.PositiveIntegerField(default=0)
    profession = models.ForeignKey(
        Profession, on_delete=models.SET_NULL, null=True, blank=True, related_name="warriors"
    )
    skill = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")

    class Meta:
        ordering = ["pk"]

    def __str__(self) -> str:
        return self.name


class SkillOfWarrior(models.Model):
    """Proficiency belongs to the warrior-skill relation, not to the skill."""

    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="proficiencies")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="proficiencies")
    level = models.PositiveIntegerField()

    class Meta:
        ordering = ["pk"]
        constraints = [
            models.UniqueConstraint(fields=["warrior", "skill"], name="unique_warrior_skill"),
        ]
