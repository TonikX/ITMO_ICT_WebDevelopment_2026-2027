import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Profession",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("title", models.CharField(max_length=120, unique=True)),
                ("description", models.TextField()),
            ],
        ),
        migrations.CreateModel(
            name="Skill",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("title", models.CharField(max_length=120, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name="SkillOfWarrior",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("level", models.PositiveIntegerField()),
                (
                    "skill",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        to="warriors_app.skill",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="Warrior",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=120)),
                (
                    "race",
                    models.CharField(
                        choices=[
                            ("s", "student"),
                            ("d", "developer"),
                            ("t", "teamlead"),
                        ],
                        max_length=1,
                    ),
                ),
                ("level", models.PositiveIntegerField(default=0)),
                (
                    "profession",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to="warriors_app.profession",
                    ),
                ),
                (
                    "skill",
                    models.ManyToManyField(
                        related_name="warriors",
                        through="warriors_app.SkillOfWarrior",
                        to="warriors_app.Skill",
                    ),
                ),
            ],
        ),
        migrations.AddField(
            model_name="skillofwarrior",
            name="warrior",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="abilities",
                to="warriors_app.warrior",
            ),
        ),
        migrations.AddConstraint(
            model_name="skillofwarrior",
            constraint=models.UniqueConstraint(
                fields=("warrior", "skill"), name="one_skill_per_warrior"
            ),
        ),
    ]
