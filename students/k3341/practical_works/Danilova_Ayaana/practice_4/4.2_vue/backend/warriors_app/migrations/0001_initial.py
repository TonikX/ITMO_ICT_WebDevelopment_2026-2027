from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Warrior",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=120)),
                ("race", models.CharField(choices=[("s", "student"), ("d", "developer"), ("t", "teamlead")], max_length=1)),
            ],
        ),
    ]
