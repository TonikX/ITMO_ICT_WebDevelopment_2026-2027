from django.db import migrations, models
from django.db.models import PROTECT


class Migration(migrations.Migration):
    dependencies = [("reception", "0003_link_floors")]

    operations = [
        migrations.RemoveField(model_name="room", name="floor"),
        migrations.RemoveField(model_name="cleaningshift", name="floor"),
        migrations.RenameField(model_name="room", old_name="floor_record", new_name="floor"),
        migrations.RenameField(model_name="cleaningshift", old_name="floor_record", new_name="floor"),
        migrations.AlterField(
            model_name="room", name="floor",
            field=models.ForeignKey(on_delete=PROTECT, related_name="rooms", to="reception.floor"),
        ),
        migrations.AlterField(
            model_name="cleaningshift", name="floor",
            field=models.ForeignKey(on_delete=PROTECT, related_name="cleaning_shifts", to="reception.floor"),
        ),
        migrations.AlterModelOptions(name="room", options={"ordering": ("floor__number", "number")}),
        migrations.AlterModelOptions(name="cleaningshift", options={"ordering": ("weekday", "floor__number", "id")}),
    ]
