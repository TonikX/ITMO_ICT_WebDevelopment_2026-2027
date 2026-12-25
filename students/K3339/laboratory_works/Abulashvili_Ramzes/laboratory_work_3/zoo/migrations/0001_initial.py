import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Department',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
            ],
            options={
                'db_table': 'department',
            },
        ),
        migrations.CreateModel(
            name='DietType',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=80, unique=True)),
            ],
            options={
                'db_table': 'diet_type',
            },
        ),
        migrations.CreateModel(
            name='Employee',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('personnel_number', models.CharField(max_length=20, unique=True)),
                ('full_name', models.CharField(max_length=160)),
                ('birth_date', models.DateField()),
                ('role', models.CharField(choices=[('keeper', 'Смотритель'), ('veterinarian', 'Ветеринар')], max_length=20)),
                ('phone', models.CharField(max_length=32)),
                ('email', models.EmailField(blank=True, max_length=254, null=True)),
            ],
            options={
                'db_table': 'employee',
            },
        ),
        migrations.CreateModel(
            name='Habitat',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120)),
                ('continent', models.CharField(max_length=50)),
                ('country', models.CharField(max_length=80)),
                ('description', models.TextField()),
            ],
            options={
                'db_table': 'habitat',
            },
        ),
        migrations.CreateModel(
            name='WinteringSite',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(max_length=20, unique=True)),
                ('country', models.CharField(max_length=80)),
            ],
            options={
                'db_table': 'wintering_site',
            },
        ),
        migrations.CreateModel(
            name='Zoo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=140)),
                ('city', models.CharField(max_length=100)),
            ],
            options={
                'db_table': 'zoo',
            },
        ),
        migrations.CreateModel(
            name='Building',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120)),
                ('season', models.CharField(choices=[('summer', 'Летнее'), ('winter', 'Зимнее')], max_length=10)),
                ('department', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='buildings', to='zoo.department')),
            ],
            options={
                'db_table': 'building',
            },
        ),
        migrations.CreateModel(
            name='Animal',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.CharField(max_length=20, unique=True)),
                ('name', models.CharField(max_length=100)),
                ('birth_date', models.DateField()),
                ('sex', models.CharField(choices=[('male', 'Самец'), ('female', 'Самка')], max_length=10)),
                ('kind', models.CharField(choices=[('mammal', 'Млекопитающее'), ('bird', 'Птица'), ('reptile', 'Рептилия'), ('other', 'Другое')], max_length=15)),
                ('group_name', models.CharField(max_length=80)),
                ('ownership', models.CharField(choices=[('owned', 'Собственность'), ('leased', 'Входящая аренда')], max_length=15)),
                ('department', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='animals', to='zoo.department')),
            ],
            options={
                'db_table': 'animal',
            },
        ),
        migrations.CreateModel(
            name='Diet',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.CharField(max_length=20, unique=True)),
                ('name', models.CharField(max_length=100)),
                ('contents', models.TextField()),
                ('type', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='diets', to='zoo.diettype')),
            ],
            options={
                'db_table': 'diet',
            },
        ),
        migrations.CreateModel(
            name='AnimalEmployee',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('animal', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='staff_assignments', to='zoo.animal')),
                ('employee', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='assignments', to='zoo.employee')),
            ],
            options={
                'db_table': 'animal_employee',
            },
        ),
        migrations.AddField(
            model_name='animal',
            name='employees',
            field=models.ManyToManyField(related_name='animals', through='zoo.AnimalEmployee', to='zoo.employee'),
        ),
        migrations.CreateModel(
            name='Enclosure',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.CharField(max_length=20)),
                ('shared', models.BooleanField(default=False)),
                ('isolated', models.BooleanField(default=False)),
                ('pool', models.BooleanField(default=False)),
                ('indoor_room', models.BooleanField(default=False)),
                ('equipment', models.TextField(blank=True, default='')),
                ('building', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='enclosures', to='zoo.building')),
                ('department', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='enclosures', to='zoo.department')),
            ],
            options={
                'db_table': 'enclosure',
            },
        ),
        migrations.AddField(
            model_name='animal',
            name='habitat',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='animals', to='zoo.habitat'),
        ),
        migrations.CreateModel(
            name='Placement',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('start_date', models.DateField()),
                ('end_date', models.DateField(blank=True, null=True)),
                ('animal', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='placements', to='zoo.animal')),
                ('enclosure', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='placements', to='zoo.enclosure')),
            ],
            options={
                'db_table': 'placement',
            },
        ),
        migrations.CreateModel(
            name='Purchase',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('received_on', models.DateField()),
                ('seller', models.CharField(max_length=160)),
                ('animal', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='purchase', to='zoo.animal')),
            ],
            options={
                'db_table': 'purchase',
            },
        ),
        migrations.CreateModel(
            name='ReptileProfile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('normal_temperature', models.DecimalField(decimal_places=1, max_digits=4)),
                ('hibernation_start', models.DateField(blank=True, null=True)),
                ('hibernation_end', models.DateField(blank=True, null=True)),
                ('animal', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='reptile_profile', to='zoo.animal')),
            ],
            options={
                'db_table': 'reptile_profile',
            },
        ),
        migrations.CreateModel(
            name='BirdMigration',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('departure_date', models.DateField()),
                ('arrival_date', models.DateField()),
                ('animal', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='migrations', to='zoo.animal')),
                ('site', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='migrations', to='zoo.winteringsite')),
            ],
            options={
                'db_table': 'bird_migration',
            },
        ),
        migrations.CreateModel(
            name='Lease',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('direction', models.CharField(choices=[('incoming', 'Взято в аренду'), ('outgoing', 'Передано в аренду')], max_length=10)),
                ('start_date', models.DateField()),
                ('end_date', models.DateField()),
                ('total_cost', models.DecimalField(decimal_places=2, max_digits=12, validators=[django.core.validators.MinValueValidator(0)])),
                ('animal', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='leases', to='zoo.animal')),
                ('zoo', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='leases', to='zoo.zoo')),
            ],
            options={
                'db_table': 'lease',
            },
        ),
        migrations.CreateModel(
            name='DietAssignment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('start_date', models.DateField()),
                ('end_date', models.DateField(blank=True, null=True)),
                ('animal', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='diet_assignments', to='zoo.animal')),
                ('diet', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='assignments', to='zoo.diet')),
            ],
            options={
                'db_table': 'diet_assignment',
                'constraints': [models.CheckConstraint(condition=models.Q(('end_date__gte', models.F('start_date'))), name='diet_assignment_date_order')],
            },
        ),
        migrations.AddConstraint(
            model_name='animalemployee',
            constraint=models.UniqueConstraint(fields=('animal', 'employee'), name='animal_employee_pair'),
        ),
        migrations.AddConstraint(
            model_name='enclosure',
            constraint=models.UniqueConstraint(fields=('department', 'number'), name='enclosure_department_number'),
        ),
        migrations.AddConstraint(
            model_name='placement',
            constraint=models.CheckConstraint(condition=models.Q(('end_date__gte', models.F('start_date'))), name='placement_date_order'),
        ),
        migrations.AddConstraint(
            model_name='reptileprofile',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('hibernation_end__isnull', True), ('hibernation_start__isnull', True)), models.Q(('hibernation_end__gte', models.F('hibernation_start')), ('hibernation_end__isnull', False), ('hibernation_start__isnull', False)), _connector='OR'), name='reptile_hibernation_dates'),
        ),
        migrations.AddConstraint(
            model_name='birdmigration',
            constraint=models.CheckConstraint(condition=models.Q(('arrival_date__gte', models.F('departure_date'))), name='bird_migration_date_order'),
        ),
        migrations.AddConstraint(
            model_name='lease',
            constraint=models.CheckConstraint(condition=models.Q(('end_date__gte', models.F('start_date'))), name='lease_date_order'),
        ),
        migrations.AddConstraint(
            model_name='lease',
            constraint=models.CheckConstraint(condition=models.Q(('total_cost__gte', 0)), name='lease_nonnegative_cost'),
        ),
    ]
