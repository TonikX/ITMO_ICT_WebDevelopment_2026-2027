from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Warrior",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("race", models.CharField(choices=[("s", "student"), ("d", "developer"), ("t", "teamlead")], max_length=1)),
            ],
            options={"ordering": ["-id"]},
        ),
    ]
