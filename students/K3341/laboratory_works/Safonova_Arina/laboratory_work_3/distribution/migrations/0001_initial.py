from django.conf import settings
import django.core.validators
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Delivery',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('quantity', models.IntegerField(validators=[django.core.validators.MinValueValidator(1)])),
                ('planned_delivery_date', models.DateField()),
                ('delivered_at', models.DateTimeField(blank=True, null=True)),
                ('status', models.TextField(choices=[('planned', 'Запланирована'), ('delivered', 'Выполнена'), ('cancelled', 'Отменена')], default='planned')),
            ],
        ),
        migrations.CreateModel(
            name='Newspaper',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.TextField()),
                ('publication_index', models.TextField(unique=True)),
                ('editor_last_name', models.TextField()),
                ('editor_first_name', models.TextField()),
                ('editor_patronymic', models.TextField()),
                ('price', models.DecimalField(decimal_places=2, max_digits=10, validators=[django.core.validators.MinValueValidator(0)])),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='newspapers', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='NewspaperIssue',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('issue_number', models.TextField()),
                ('release_date', models.DateField()),
                ('price', models.DecimalField(decimal_places=2, max_digits=10, validators=[django.core.validators.MinValueValidator(0)])),
                ('newspaper', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='issues', to='distribution.newspaper')),
            ],
        ),
        migrations.CreateModel(
            name='PostOffice',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.TextField(unique=True)),
                ('address', models.TextField()),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='post_offices', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='PrintingHouse',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.TextField()),
                ('address', models.TextField()),
                ('closed_at', models.DateTimeField(blank=True, null=True)),
            ],
        ),
        migrations.CreateModel(
            name='PrintRun',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('circulation', models.IntegerField(validators=[django.core.validators.MinValueValidator(1)])),
                ('planned_print_date', models.DateField()),
                ('printed_at', models.DateTimeField(blank=True, null=True)),
                ('status', models.TextField(choices=[('planned', 'Запланирован'), ('printed', 'Напечатан'), ('cancelled', 'Отменён')], default='planned')),
                ('issue', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='print_runs', to='distribution.newspaperissue')),
                ('post_offices', models.ManyToManyField(related_name='print_runs', through='distribution.Delivery', to='distribution.PostOffice')),
                ('printing_house', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='print_runs', to='distribution.printinghouse')),
            ],
        ),
        migrations.AddField(
            model_name='newspaperissue',
            name='printing_houses',
            field=models.ManyToManyField(related_name='issues', through='distribution.PrintRun', to='distribution.PrintingHouse'),
        ),
        migrations.AddField(
            model_name='delivery',
            name='post_office',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='deliveries', to='distribution.postoffice'),
        ),
        migrations.AddField(
            model_name='delivery',
            name='print_run',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='deliveries', to='distribution.printrun'),
        ),
        migrations.AddConstraint(
            model_name='printrun',
            constraint=models.CheckConstraint(check=models.Q(('circulation__gt', 0)), name='positive_circulation'),
        ),
        migrations.AddConstraint(
            model_name='printrun',
            constraint=models.CheckConstraint(check=models.Q(models.Q(('printed_at__isnull', False), ('status', 'printed')), models.Q(('printed_at__isnull', True), ('status__in', ['planned', 'cancelled'])), _connector='OR'), name='valid_print_time'),
        ),
        migrations.AddConstraint(
            model_name='newspaperissue',
            constraint=models.CheckConstraint(check=models.Q(('price__gte', 0)), name='issue_price_nonnegative'),
        ),
        migrations.AlterUniqueTogether(
            name='newspaperissue',
            unique_together={('newspaper', 'issue_number', 'release_date')},
        ),
        migrations.AddConstraint(
            model_name='newspaper',
            constraint=models.CheckConstraint(check=models.Q(('price__gte', 0)), name='newspaper_price_nonnegative'),
        ),
        migrations.AddConstraint(
            model_name='delivery',
            constraint=models.CheckConstraint(check=models.Q(('quantity__gt', 0)), name='positive_quantity'),
        ),
        migrations.AddConstraint(
            model_name='delivery',
            constraint=models.CheckConstraint(check=models.Q(models.Q(('delivered_at__isnull', False), ('status', 'delivered')), models.Q(('delivered_at__isnull', True), ('status__in', ['planned', 'cancelled'])), _connector='OR'), name='valid_delivery_time'),
        ),
    ]
