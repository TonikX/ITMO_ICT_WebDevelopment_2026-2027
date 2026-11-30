"""Create a closed week until the administrator configures actual hours."""

from django.db import migrations


def create_week(apps, schema_editor) -> None:
    """Populate all seven days without inventing a club timetable."""
    opening_hours = apps.get_model("club", "OpeningHours")
    for weekday in range(1, 8):
        opening_hours.objects.using(schema_editor.connection.alias).get_or_create(
            weekday=weekday, defaults={"is_closed": True}
        )


class Migration(migrations.Migration):
    """Preserve configured hours when rolling back only the seed operation."""

    dependencies = [("club", "0001_initial")]
    operations = [migrations.RunPython(create_week, migrations.RunPython.noop)]
