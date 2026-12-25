from django.conf import settings
from django.db import migrations, models
from django.db.migrations.exceptions import IrreversibleError
from django.utils import timezone
import django.db.models.deletion


def move_users_and_owners(apps, schema_editor):
    database = schema_editor.connection.alias
    connection = schema_editor.connection
    User = apps.get_model("accounts", "User")
    Owner = apps.get_model("project_first_app", "Owner")
    Ownership = apps.get_model("project_first_app", "Ownership")
    DriverLicense = apps.get_model("project_first_app", "DriverLicense")
    quote = connection.ops.quote_name
    tables = set(connection.introspection.table_names())

    if "auth_user" in tables:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, password, last_login, is_superuser, username, first_name, "
                "last_name, email, is_staff, is_active, date_joined "
                "FROM auth_user ORDER BY id"
            )
            legacy_users = cursor.fetchall()
    else:
        legacy_users = []

    usernames = {row[4].casefold() for row in legacy_users}
    for row in legacy_users:
        (
            user_id,
            password,
            last_login,
            is_superuser,
            username,
            first_name,
            last_name,
            email,
            is_staff,
            is_active,
            date_joined,
        ) = row
        if last_login is not None and timezone.is_naive(last_login):
            last_login = timezone.make_aware(last_login)
        if timezone.is_naive(date_joined):
            date_joined = timezone.make_aware(date_joined)
        User.objects.using(database).create(
            pk=user_id,
            password=password,
            last_login=last_login,
            is_superuser=is_superuser,
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            is_staff=is_staff,
            is_active=is_active,
            date_joined=date_joined,
        )

    groups = User.groups.through._meta
    groups_user_column = groups.get_field("user").column
    groups_group_column = groups.get_field("group").column
    permissions = User.user_permissions.through._meta
    permissions_user_column = permissions.get_field("user").column
    permissions_permission_column = permissions.get_field("permission").column

    with connection.cursor() as cursor:
        for table, user_column, related_column, source_table in (
            (
                groups.db_table,
                groups_user_column,
                groups_group_column,
                "auth_user_groups",
            ),
            (
                permissions.db_table,
                permissions_user_column,
                permissions_permission_column,
                "auth_user_user_permissions",
            ),
        ):
            if source_table in tables:
                cursor.execute(
                    f"INSERT INTO {quote(table)} "
                    f"({quote(user_column)}, {quote(related_column)}) "
                    f"SELECT {quote(user_column)}, {quote(related_column)} "
                    f"FROM {quote(source_table)}"
                )

    user_id_by_owner_id = {}
    max_auth_user_id = max((row[0] for row in legacy_users), default=0)
    for owner in Owner.objects.using(database).order_by("pk").iterator():
        username = f"legacy_owner_{owner.pk}"
        suffix = 1
        while username.casefold() in usernames:
            username = f"legacy_owner_{owner.pk}_{suffix}"
            suffix += 1
        usernames.add(username.casefold())
        user_id = max_auth_user_id + owner.pk
        User.objects.using(database).create(
            pk=user_id,
            username=username,
            first_name=owner.first_name,
            last_name=owner.surname,
            birth_date=owner.birth_date,
            password="!",
            is_active=True,
        )
        user_id_by_owner_id[owner.pk] = user_id

    for ownership in Ownership.objects.using(database).iterator():
        if ownership.owner_id is not None:
            ownership.owner_user_id = user_id_by_owner_id[ownership.owner_id]
            ownership.save(update_fields=["owner_user"])

    for license_record in DriverLicense.objects.using(database).iterator():
        license_record.owner_user_id = user_id_by_owner_id[license_record.owner_id]
        license_record.save(update_fields=["owner_user"])


def prevent_data_loss_on_reverse(apps, schema_editor):
    raise IrreversibleError(
        "Owner records were merged into accounts.User; reversing would discard "
        "user data."
    )


class Migration(migrations.Migration):
    dependencies = [
        ("project_first_app", "0003_seed_practice2_data"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="ownership",
            name="owner_user",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="+",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name="driverlicense",
            name="owner_user",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="+",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(move_users_and_owners, prevent_data_loss_on_reverse),
        migrations.RemoveField(
            model_name="ownership",
            name="owner",
        ),
        migrations.RemoveField(
            model_name="driverlicense",
            name="owner",
        ),
        migrations.RenameField(
            model_name="ownership",
            old_name="owner_user",
            new_name="owner",
        ),
        migrations.RenameField(
            model_name="driverlicense",
            old_name="owner_user",
            new_name="owner",
        ),
        migrations.AlterField(
            model_name="ownership",
            name="owner",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="ownerships",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AlterField(
            model_name="driverlicense",
            name="owner",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="driver_licenses",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RemoveField(
            model_name="car",
            name="owners",
        ),
        migrations.AddField(
            model_name="car",
            name="owners",
            field=models.ManyToManyField(
                through="project_first_app.Ownership",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.DeleteModel(
            name="Owner",
        ),
    ]
