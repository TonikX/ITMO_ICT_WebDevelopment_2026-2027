from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.db import migrations, models
import django.db.models.deletion


def link_owners_to_users(apps, schema_editor):
    database = schema_editor.connection.alias
    owners = apps.get_model("project_first_app", "CarOwner").objects.using(database)
    users = apps.get_model("project_first_app", "User").objects.using(database)

    for model_name in ("Ownership", "DriverLicense"):
        records = apps.get_model("project_first_app", model_name).objects.using(database)
        if records.filter(user_id__isnull=False).exists():
            raise RuntimeError(f"Existing records use the temporary user link in {model_name}.")

    for owner in owners.order_by("pk").iterator():
        base_username = f"owner_{owner.pk}"
        username = base_username
        suffix = 2
        while users.filter(username=username).exists():
            username = f"{base_username}_{suffix}"
            suffix += 1

        user = users.create(
            username=username,
            password=make_password(None),
            first_name=owner.first_name,
            last_name=owner.last_name,
            birth_date=owner.birth_date,
        )
        owners.filter(pk=owner.pk).update(user_id=user.pk)


class Migration(migrations.Migration):
    dependencies = [("project_first_app", "0004_auto_20261217_2337")]

    operations = [
        migrations.AddField(
            model_name="carowner",
            name="user",
            field=models.OneToOneField(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="car_owner",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(link_owners_to_users),
    ]
