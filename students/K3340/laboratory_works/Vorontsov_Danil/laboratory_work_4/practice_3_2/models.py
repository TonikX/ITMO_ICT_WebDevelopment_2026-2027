from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True, default="")


class Skill(models.Model):
    title = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True, default="")


class Warrior(models.Model):
    class Race(models.TextChoices):
        HUMAN = "human", "Человек"
        ELF = "elf", "Эльф"
        DWARF = "dwarf", "Гном"
        ORC = "orc", "Орк"

    name = models.CharField(max_length=100)
    race = models.CharField(max_length=12, choices=Race.choices)
    level = models.PositiveSmallIntegerField(default=1)
    profession = models.ForeignKey(Profession, on_delete=models.PROTECT, related_name="warriors")
    skills = models.ManyToManyField(Skill, through="WarriorSkill", related_name="warriors")

    class Meta:
        ordering = ["pk"]


class WarriorSkill(models.Model):
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="skill_levels")
    skill = models.ForeignKey(Skill, on_delete=models.PROTECT, related_name="warrior_levels")
    level = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["pk"]
        constraints = [
            models.UniqueConstraint(fields=["warrior", "skill"], name="one_skill_level_per_warrior"),
        ]
