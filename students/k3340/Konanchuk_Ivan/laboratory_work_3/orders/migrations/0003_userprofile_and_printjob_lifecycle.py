from datetime import timedelta

import django.core.validators
import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


def populate_existing_print_jobs(apps, schema_editor):
    PrintJob = apps.get_model("orders", "PrintJob")
    for job in PrintJob.objects.select_related("item__order").all():
        finished = job.finished_at or django.utils.timezone.now()
        order_created = job.item.order.created_at
        started = max(order_created, finished - timedelta(hours=1))
        if started > finished:
            started = finished
        job.status = "completed"
        job.planned_qty = max(job.printed_qty, 1)
        job.estimated_duration_min = max(1, int((finished - started).total_seconds() // 60) or 60)
        job.started_at = started
        job.finished_at = finished
        job.save(update_fields=["status", "planned_qty", "estimated_duration_min", "started_at", "finished_at"])


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("orders", "0002_create_operators_group"),
    ]

    operations = [
        migrations.CreateModel(
            name="UserProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("phone", models.CharField(blank=True, default="", max_length=32, verbose_name="Телефон")),
                ("telegram", models.CharField(blank=True, default="", max_length=64, verbose_name="Telegram")),
                ("bio", models.TextField(blank=True, default="", max_length=500, verbose_name="О себе")),
                ("avatar_url", models.URLField(blank=True, default="", max_length=300, verbose_name="Ссылка на аватар")),
                (
                    "user",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="profile",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="Пользователь",
                    ),
                ),
            ],
            options={
                "verbose_name": "Профиль пользователя",
                "verbose_name_plural": "Профили пользователей",
            },
        ),
        migrations.RenameField(
            model_name="printjob",
            old_name="printed_at",
            new_name="finished_at",
        ),
        migrations.AlterField(
            model_name="printjob",
            name="finished_at",
            field=models.DateTimeField(blank=True, null=True, verbose_name="Время окончания"),
        ),
        migrations.AlterField(
            model_name="printjob",
            name="printed_qty",
            field=models.IntegerField(
                default=0,
                validators=[django.core.validators.MinValueValidator(0)],
                verbose_name="Число годных экземпляров",
            ),
        ),
        migrations.AddField(
            model_name="printjob",
            name="status",
            field=models.CharField(
                choices=[("printing", "Печатается"), ("completed", "Завершён"), ("cancelled", "Отменён")],
                default="printing",
                max_length=16,
                verbose_name="Статус",
            ),
        ),
        migrations.AddField(
            model_name="printjob",
            name="planned_qty",
            field=models.IntegerField(
                default=1,
                validators=[django.core.validators.MinValueValidator(1)],
                verbose_name="План, шт.",
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="printjob",
            name="estimated_duration_min",
            field=models.IntegerField(
                default=60,
                validators=[django.core.validators.MinValueValidator(1)],
                verbose_name="Оценка времени, мин",
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="printjob",
            name="started_at",
            field=models.DateTimeField(default=django.utils.timezone.now, verbose_name="Время начала"),
        ),
        migrations.AlterModelOptions(
            name="printjob",
            options={
                "ordering": ["started_at", "id"],
                "verbose_name": "Запуск печати",
                "verbose_name_plural": "Запуски печати",
            },
        ),
        migrations.RunPython(populate_existing_print_jobs, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="printjob",
            constraint=models.CheckConstraint(
                condition=models.Q(("planned_qty__gt", 0)),
                name="job_planned_qty_positive",
            ),
        ),
        migrations.AddConstraint(
            model_name="printjob",
            constraint=models.CheckConstraint(
                condition=models.Q(("estimated_duration_min__gt", 0)),
                name="job_estimated_duration_positive",
            ),
        ),
        migrations.AddConstraint(
            model_name="printjob",
            constraint=models.CheckConstraint(
                condition=models.Q(
                    models.Q(("finished_at__isnull", True), ("printed_qty", 0), ("status", "printing")),
                    models.Q(
                        ("finished_at__gte", models.F("started_at")),
                        ("finished_at__isnull", False),
                        ("status__in", ["completed", "cancelled"]),
                    ),
                    _connector="OR",
                ),
                name="job_status_state_valid",
            ),
        ),
        migrations.AddConstraint(
            model_name="printjob",
            constraint=models.UniqueConstraint(
                condition=models.Q(("status", "printing")),
                fields=("printer",),
                name="unique_active_print_job_per_printer",
            ),
        ),
    ]
