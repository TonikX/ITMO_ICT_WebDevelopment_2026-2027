from datetime import timezone

import django.contrib.auth.models
import django.contrib.auth.validators
import django.core.validators
import django.utils.timezone
from django.db import migrations, models


def transfer_accounts(apps, schema_editor):
    Owner = apps.get_model('project_first_app', 'Owner')
    database = schema_editor.connection.alias
    tables = schema_editor.connection.introspection.table_names()
    old_accounts = []
    if 'auth_user' in tables:
        with schema_editor.connection.cursor() as cursor:
            cursor.execute('SELECT id, username, password, first_name, last_name, email, is_staff, is_active, is_superuser, last_login, date_joined FROM auth_user')
            columns = [column[0] for column in cursor.description]
            old_accounts = [dict(zip(columns, row)) for row in cursor.fetchall()]

    reserved_names = {account['username'] for account in old_accounts}
    reserved_names.update(Owner.objects.using(database).exclude(username=None).values_list('username', flat=True))
    for owner in Owner.objects.using(database).filter(username=None).order_by('pk'):
        username = f'owner_{owner.pk}'
        while username in reserved_names:
            username = f'_{username}'
        owner.username = username
        owner.password = '!'
        owner.save(using=database, update_fields=['username', 'password'])
        reserved_names.add(username)

    if not old_accounts:
        return

    account_ids = {}
    for account in old_accounts:
        old_id = account.pop('id')
        for field in ('last_login', 'date_joined'):
            value = account[field]
            if value is not None and value.tzinfo is None:
                account[field] = value.replace(tzinfo=timezone.utc)
        user = Owner.objects.using(database).create(**account)
        account_ids[old_id] = user.pk

    with schema_editor.connection.cursor() as cursor:
        for relation, target in (('groups', 'group'), ('user_permissions', 'permission')):
            old_table = f'auth_user_{relation}'
            if old_table not in tables:
                continue
            cursor.execute(f'SELECT user_id, {target}_id FROM {old_table}')
            memberships = cursor.fetchall()
            through = Owner._meta.get_field(relation).remote_field.through
            for old_id, target_id in memberships:
                through.objects.using(database).create(**{'owner_id': account_ids[old_id], f'{target}_id': target_id})

        if 'django_admin_log' in tables:
            cases = ' '.join('WHEN %s THEN %s' for _ in account_ids)
            parameters = [value for pair in account_ids.items() for value in pair]
            cursor.execute(f'UPDATE django_admin_log SET user_id = CASE user_id {cases} ELSE user_id END', parameters)

    LogEntry = apps.get_model('admin', 'LogEntry')
    new_field = LogEntry._meta.get_field('user')
    old_field = new_field.clone()
    old_field.remote_field.model = apps.get_model('auth', 'User')
    old_field.set_attributes_from_name('user')
    old_field.model = LogEntry
    schema_editor.alter_field(LogEntry, old_field, new_field)


class Migration(migrations.Migration):

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
        ('admin', '0003_logentry_add_action_flag_choices'),
        ('project_first_app', '0001_initial'),
    ]

    operations = [
        migrations.AlterModelManagers(
            name='owner',
            managers=[
                ('objects', django.contrib.auth.models.UserManager()),
            ],
        ),
        migrations.AddField(
            model_name='owner',
            name='date_joined',
            field=models.DateTimeField(default=django.utils.timezone.now, verbose_name='date joined'),
        ),
        migrations.AddField(
            model_name='owner',
            name='email',
            field=models.EmailField(blank=True, max_length=254, verbose_name='email address'),
        ),
        migrations.AddField(
            model_name='owner',
            name='groups',
            field=models.ManyToManyField(blank=True, help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.', related_name='user_set', related_query_name='user', to='auth.group', verbose_name='groups'),
        ),
        migrations.AddField(
            model_name='owner',
            name='home_address',
            field=models.CharField(blank=True, max_length=255, verbose_name='Домашний адрес'),
        ),
        migrations.AddField(
            model_name='owner',
            name='is_active',
            field=models.BooleanField(default=True, help_text='Designates whether this user should be treated as active. Unselect this instead of deleting accounts.', verbose_name='active'),
        ),
        migrations.AddField(
            model_name='owner',
            name='is_staff',
            field=models.BooleanField(default=False, help_text='Designates whether the user can log into this admin site.', verbose_name='staff status'),
        ),
        migrations.AddField(
            model_name='owner',
            name='is_superuser',
            field=models.BooleanField(default=False, help_text='Designates that this user has all permissions without explicitly assigning them.', verbose_name='superuser status'),
        ),
        migrations.AddField(
            model_name='owner',
            name='last_login',
            field=models.DateTimeField(blank=True, null=True, verbose_name='last login'),
        ),
        migrations.AddField(
            model_name='owner',
            name='nationality',
            field=models.CharField(blank=True, max_length=50, verbose_name='Национальность'),
        ),
        migrations.AddField(
            model_name='owner',
            name='passport_number',
            field=models.CharField(blank=True, max_length=10, null=True, unique=True, validators=[django.core.validators.RegexValidator('^[0-9]{10}$', 'Введите серию и номер паспорта: 10 цифр без пробелов.')], verbose_name='Номер паспорта'),
        ),
        migrations.AddField(
            model_name='owner',
            name='password',
            field=models.CharField(default='!', max_length=128, verbose_name='password'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='owner',
            name='user_permissions',
            field=models.ManyToManyField(blank=True, help_text='Specific permissions for this user.', related_name='user_set', related_query_name='user', to='auth.permission', verbose_name='user permissions'),
        ),
        migrations.AddField(
            model_name='owner',
            name='username',
            field=models.CharField(max_length=150, null=True, unique=True, validators=[django.contrib.auth.validators.UnicodeUsernameValidator()], verbose_name='Имя пользователя'),
        ),
        migrations.RunPython(transfer_accounts),
        migrations.AlterField(
            model_name='owner',
            name='username',
            field=models.CharField(error_messages={'unique': 'A user with that username already exists.'}, help_text='Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.', max_length=150, unique=True, validators=[django.contrib.auth.validators.UnicodeUsernameValidator()], verbose_name='username'),
        ),
    ]
