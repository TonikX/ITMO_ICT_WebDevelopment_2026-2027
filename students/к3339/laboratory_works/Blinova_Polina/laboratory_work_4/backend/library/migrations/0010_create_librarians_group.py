from django.db import migrations


def create_librarians_group(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.using(schema_editor.connection.alias).get_or_create(
        name='Librarians'
    )


class Migration(migrations.Migration):
    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
        ('library', '0009_update_education_choices'),
    ]
    operations = [
        migrations.RunPython(create_librarians_group, migrations.RunPython.noop),
    ]
