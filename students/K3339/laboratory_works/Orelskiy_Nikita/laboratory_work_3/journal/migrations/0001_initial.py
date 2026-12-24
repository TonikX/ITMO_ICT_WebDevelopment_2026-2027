import django.core.validators
import django.db.models.deletion
import django.db.models.expressions
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Ascent",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("route_description", models.TextField()),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("planned", "Запланировано"),
                            ("active", "В процессе"),
                            ("completed", "Завершено"),
                            ("cancelled", "Отменено"),
                        ],
                        default="planned",
                        max_length=16,
                    ),
                ),
                ("planned_start", models.DateTimeField()),
                ("planned_end", models.DateTimeField()),
                ("actual_start", models.DateTimeField(null=True)),
                ("actual_end", models.DateTimeField(null=True)),
                ("group_success", models.BooleanField(null=True)),
                ("group_note", models.TextField(blank=True, null=True)),
            ],
        ),
        migrations.CreateModel(
            name="Climber",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("full_name", models.CharField(max_length=150)),
                ("address", models.TextField()),
                ("phone", models.CharField(max_length=30)),
            ],
        ),
        migrations.CreateModel(
            name="Club",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("name", models.CharField(max_length=150)),
                ("country", models.CharField(max_length=100)),
                ("city", models.CharField(max_length=100)),
                ("contact_person", models.CharField(max_length=150)),
                ("email", models.EmailField(max_length=254)),
                ("phone", models.CharField(max_length=30)),
            ],
        ),
        migrations.CreateModel(
            name="Mountain",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("name", models.CharField(max_length=120)),
                (
                    "height_m",
                    models.PositiveIntegerField(
                        validators=[django.core.validators.MinValueValidator(1)]
                    ),
                ),
                ("country", models.CharField(max_length=100)),
                ("region", models.CharField(max_length=100)),
            ],
        ),
        migrations.CreateModel(
            name="Section",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("name", models.CharField(max_length=120)),
                (
                    "club",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="sections",
                        to="journal.club",
                    ),
                ),
            ],
            options={
                "unique_together": {("club", "name")},
            },
        ),
        migrations.CreateModel(
            name="Participation",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("is_leader", models.BooleanField(default=False)),
                ("individual_success", models.BooleanField(null=True)),
                ("incident_type", models.CharField(blank=True, max_length=20, null=True)),
                ("incident_description", models.TextField(blank=True, null=True)),
                (
                    "ascent",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="participants",
                        to="journal.ascent",
                    ),
                ),
                (
                    "climber",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="participations",
                        to="journal.climber",
                    ),
                ),
            ],
        ),
        migrations.AddField(
            model_name="climber",
            name="club",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="climbers",
                to="journal.club",
            ),
        ),
        migrations.AddField(
            model_name="climber",
            name="user",
            field=models.OneToOneField(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name="ascent",
            name="climbers",
            field=models.ManyToManyField(
                related_name="ascents", through="journal.Participation", to="journal.Climber"
            ),
        ),
        migrations.AddField(
            model_name="ascent",
            name="mountain",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="ascents",
                to="journal.mountain",
            ),
        ),
        migrations.AddField(
            model_name="ascent",
            name="section",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="ascents",
                to="journal.section",
            ),
        ),
        migrations.AddConstraint(
            model_name="participation",
            constraint=models.UniqueConstraint(fields=("ascent", "climber"), name="one_seat"),
        ),
        migrations.AddConstraint(
            model_name="participation",
            constraint=models.UniqueConstraint(
                condition=models.Q(("is_leader", True)), fields=("ascent",), name="one_leader"
            ),
        ),
        migrations.AddConstraint(
            model_name="ascent",
            constraint=models.CheckConstraint(
                check=models.Q(
                    ("planned_end__gt", django.db.models.expressions.F("planned_start"))
                ),
                name="plan_order",
            ),
        ),
        migrations.AddConstraint(
            model_name="ascent",
            constraint=models.CheckConstraint(
                check=models.Q(
                    ("actual_end__gt", django.db.models.expressions.F("actual_start"))
                ),
                name="actual_order",
            ),
        ),
    ]
