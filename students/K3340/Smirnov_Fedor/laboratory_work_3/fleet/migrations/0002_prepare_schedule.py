from django.db import migrations, models
import django.db.models.deletion as deletion

from fleet.fields import PostgresCharField


class Migration(migrations.Migration):
    dependencies = [("fleet", "0001_initial")]

    operations = [
        migrations.RunSQL(
            "CREATE TYPE shift_result AS ENUM ('planned', 'operated', 'cancelled');"
            "CREATE TYPE absence_reason AS ENUM ('breakdown', 'no_driver');",
            "DROP TYPE absence_reason; DROP TYPE shift_result;",
        ),
        migrations.RemoveField("route", "scheduled_buses"),
        migrations.AlterUniqueTogether("shift", set()),
        migrations.RenameModel("Shift", "WorkSchedule"),
        migrations.RenameModel("Absence", "ServiceAbsence"),
        migrations.RenameField("driverclass", "number", "class_number"),
        migrations.RenameField("route", "number", "route_number"),
        migrations.RenameField("workschedule", "shift", "shift_number"),
        migrations.RenameField("workschedule", "driver", "planned_driver"),
        migrations.RenameField("workschedule", "bus", "planned_bus"),
        migrations.RenameField("workschedule", "id", "schedule_id"),
        migrations.RenameField("serviceabsence", "id", "absence_id"),
        migrations.RenameField("driver", "id", "employee_number"),
        migrations.RenameField("bus", "id", "bus_id"),
        migrations.RenameField("route", "id", "route_id"),
        migrations.RenameField("bustype", "id", "bus_type_id"),
        migrations.RenameField("payrate", "id", "pay_rate_id"),
        migrations.AlterModelOptions("workschedule", {"ordering": ["date", "shift_number", "pk"]}),
        migrations.AddField("workschedule", "result", PostgresCharField(
            sql_type="shift_result", max_length=9, default="planned", db_default="planned",
            choices=[("planned", "Запланирована"), ("operated", "Выполнена"), ("cancelled", "Отменена")],
        )),
        migrations.AddField("workschedule", "actual_driver", models.ForeignKey(
            to="fleet.driver", on_delete=deletion.PROTECT, null=True, blank=True, related_name="actual_shifts",
        )),
        migrations.AddField("workschedule", "actual_bus", models.ForeignKey(
            to="fleet.bus", on_delete=deletion.PROTECT, null=True, blank=True, related_name="actual_shifts",
        )),
        migrations.AddField("serviceabsence", "schedule", models.OneToOneField(
            to="fleet.workschedule", on_delete=deletion.PROTECT, null=True, related_name="absence",
        )),
    ]
