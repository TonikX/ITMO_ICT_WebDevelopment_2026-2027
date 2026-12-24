from django.core.validators import MinValueValidator
from django.db import migrations, models
from django.db.models import PROTECT


class Migration(migrations.Migration):
    dependencies = [("reception", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="Floor",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("number", models.PositiveSmallIntegerField(unique=True, validators=[MinValueValidator(1)])),
            ],
            options={"ordering": ("number",)},
        ),
        migrations.AddField(
            model_name="room", name="floor_record",
            field=models.ForeignKey(null=True, on_delete=PROTECT, related_name="rooms", to="reception.floor"),
        ),
        migrations.AddField(
            model_name="cleaningshift", name="floor_record",
            field=models.ForeignKey(null=True, on_delete=PROTECT, related_name="cleaning_shifts", to="reception.floor"),
        ),
        migrations.AlterField(
            model_name="room", name="floor",
            field=models.PositiveSmallIntegerField(null=True, validators=[MinValueValidator(1)]),
        ),
        migrations.AlterField(
            model_name="cleaningshift", name="floor",
            field=models.PositiveSmallIntegerField(null=True, validators=[MinValueValidator(1)]),
        ),
    ]
