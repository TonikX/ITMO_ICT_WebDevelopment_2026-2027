from django.db import models


class Profession(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()


class Skill(models.Model):
    title = models.CharField(max_length=100)


class Warrior(models.Model):
    race = models.CharField(max_length=50)
    name = models.CharField(max_length=100)
    level = models.PositiveIntegerField()
    skill = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors")
    profession = models.ForeignKey(
        Profession, on_delete=models.CASCADE, related_name="warriors", blank=True, null=True,
    )


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="skill_warriors")
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, related_name="warrior_skills")
    level = models.PositiveIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["warrior", "skill"], name="unique_warrior_skill")]
