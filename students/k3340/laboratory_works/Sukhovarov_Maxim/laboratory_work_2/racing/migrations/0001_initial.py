from decimal import Decimal
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.core.validators


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Race",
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
                ("title", models.CharField(max_length=150, verbose_name="Название")),
                ("location", models.CharField(max_length=150, verbose_name="Место")),
                ("date", models.DateField(verbose_name="Дата гонки")),
                (
                    "discipline",
                    models.CharField(max_length=80, verbose_name="Дисциплина"),
                ),
                ("description", models.TextField(verbose_name="Описание")),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("upcoming", "Регистрация открыта"),
                            ("live", "В процессе"),
                            ("finished", "Завершена"),
                        ],
                        default="upcoming",
                        max_length=12,
                        verbose_name="Статус",
                    ),
                ),
            ],
            options={
                "ordering": ["-date", "-pk"],
                "verbose_name": "гонка",
                "verbose_name_plural": "Гонки",
            },
        ),
        migrations.CreateModel(
            name="Registration",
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
                (
                    "full_name",
                    models.CharField(max_length=150, verbose_name="ФИО гонщика"),
                ),
                ("team", models.CharField(max_length=100, verbose_name="Команда")),
                (
                    "car_description",
                    models.CharField(
                        max_length=250, verbose_name="Автомобиль и его описание"
                    ),
                ),
                ("bio", models.TextField(verbose_name="Описание участника")),
                (
                    "experience",
                    models.PositiveSmallIntegerField(
                        validators=[django.core.validators.MaxValueValidator(80)],
                        verbose_name="Опыт (лет)",
                    ),
                ),
                (
                    "car_class",
                    models.CharField(
                        choices=[
                            ("D", "D"),
                            ("C", "C"),
                            ("B", "B"),
                            ("A", "A"),
                            ("S1", "S1"),
                            ("S2", "S2"),
                            ("X", "X"),
                        ],
                        max_length=2,
                        verbose_name="Класс участника",
                    ),
                ),
                (
                    "created_at",
                    models.DateTimeField(auto_now_add=True, verbose_name="Создана"),
                ),
                (
                    "race",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="registrations",
                        to="racing.race",
                        verbose_name="Гонка",
                    ),
                ),
                (
                    "owner",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="race_registrations",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="Пользователь",
                    ),
                ),
            ],
            options={
                "ordering": ["full_name", "pk"],
                "verbose_name": "регистрация гонщика",
                "verbose_name_plural": "Регистрации гонщиков",
                "constraints": [
                    models.UniqueConstraint(
                        fields=("race", "owner", "full_name"),
                        name="unique_driver_registration",
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="Result",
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
                (
                    "run_number",
                    models.PositiveSmallIntegerField(
                        default=1,
                        validators=[django.core.validators.MinValueValidator(1)],
                        verbose_name="Номер заезда",
                    ),
                ),
                ("run_date", models.DateField(verbose_name="Дата заезда")),
                (
                    "elapsed",
                    models.DecimalField(
                        decimal_places=3,
                        max_digits=9,
                        validators=[
                            django.core.validators.MinValueValidator(Decimal("0.001"))
                        ],
                        verbose_name="Время (секунды)",
                    ),
                ),
                (
                    "position",
                    models.PositiveSmallIntegerField(
                        validators=[django.core.validators.MinValueValidator(1)],
                        verbose_name="Место в заезде",
                    ),
                ),
                (
                    "note",
                    models.CharField(
                        blank=True,
                        max_length=150,
                        verbose_name="Примечание / результат",
                    ),
                ),
                (
                    "registration",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="results",
                        to="racing.registration",
                        verbose_name="Участник",
                    ),
                ),
            ],
            options={
                "ordering": ["run_number", "position", "elapsed", "pk"],
                "verbose_name": "результат заезда",
                "verbose_name_plural": "Результаты заездов",
                "constraints": [
                    models.UniqueConstraint(
                        fields=("registration", "run_number"), name="unique_driver_run"
                    ),
                    models.CheckConstraint(
                        condition=models.Q(
                            ("elapsed__gt", 0),
                            ("position__gte", 1),
                            ("run_number__gte", 1),
                        ),
                        name="valid_run_values",
                    ),
                ],
            },
        ),
        migrations.CreateModel(
            name="Comment",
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
                ("run_date", models.DateField(verbose_name="Дата заезда")),
                ("text", models.TextField(max_length=2000, verbose_name="Комментарий")),
                (
                    "kind",
                    models.CharField(
                        choices=[
                            ("partnership", "Вопрос о сотрудничестве"),
                            ("racing", "Вопрос о гонках"),
                            ("other", "Иное"),
                        ],
                        max_length=15,
                        verbose_name="Тип комментария",
                    ),
                ),
                (
                    "rating",
                    models.PositiveSmallIntegerField(
                        validators=[
                            django.core.validators.MinValueValidator(1),
                            django.core.validators.MaxValueValidator(10),
                        ],
                        verbose_name="Рейтинг",
                    ),
                ),
                (
                    "created_at",
                    models.DateTimeField(auto_now_add=True, verbose_name="Опубликован"),
                ),
                (
                    "race",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="comments",
                        to="racing.race",
                        verbose_name="Гонка",
                    ),
                ),
                (
                    "author",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="race_comments",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="Автор",
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at", "-pk"],
                "verbose_name": "комментарий",
                "verbose_name_plural": "Комментарии",
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(("rating__gte", 1), ("rating__lte", 10)),
                        name="rating_between_1_and_10",
                    )
                ],
            },
        ),
    ]
