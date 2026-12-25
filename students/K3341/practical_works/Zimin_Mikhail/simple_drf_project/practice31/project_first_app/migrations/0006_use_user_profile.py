from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def restore_owner_fields(apps, schema_editor):
    owners = apps.get_model("project_first_app", "CarOwner").objects.using(
        schema_editor.connection.alias
    )
    for owner in owners.select_related("user").iterator():
        owners.filter(pk=owner.pk).update(
            first_name=owner.user.first_name[:30],
            last_name=owner.user.last_name[:30],
            birth_date=owner.user.birth_date,
        )


class Migration(migrations.Migration):
    dependencies = [("project_first_app", "0005_link_owners_to_users")]

    operations = [
        migrations.AlterField(
            model_name="carowner",
            name="first_name",
            field=models.CharField(max_length=30, null=True),
        ),
        migrations.AlterField(
            model_name="carowner",
            name="last_name",
            field=models.CharField(max_length=30, null=True),
        ),
        migrations.RunPython(migrations.RunPython.noop, restore_owner_fields),
        migrations.RemoveField(model_name="carowner", name="first_name"),
        migrations.RemoveField(model_name="carowner", name="last_name"),
        migrations.RemoveField(model_name="carowner", name="birth_date"),
        migrations.RemoveField(model_name="ownership", name="user"),
        migrations.RemoveField(model_name="driverlicense", name="user"),
        migrations.AlterField(
            model_name="carowner",
            name="user",
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="car_owner",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
