import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Author',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.TextField()),
            ],
            options={
                'db_table': 'author',
            },
        ),
        migrations.CreateModel(
            name='Book',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.TextField()),
                ('publisher', models.TextField()),
                ('publication_year', models.SmallIntegerField()),
                ('section', models.TextField()),
                ('cipher', models.TextField(unique=True)),
            ],
            options={
                'db_table': 'book',
            },
        ),
        migrations.CreateModel(
            name='Reader',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ticket_number', models.TextField(unique=True)),
                ('passport_number', models.TextField(unique=True)),
                ('last_name', models.TextField()),
                ('first_name', models.TextField()),
                ('middle_name', models.TextField(blank=True, null=True)),
                ('birth_date', models.DateField()),
                ('address', models.TextField()),
                ('phone', models.TextField()),
                ('education_level', models.TextField(choices=[('primary', 'Начальное'), ('secondary', 'Среднее'), ('higher', 'Высшее')])),
                ('has_academic_degree', models.BooleanField(default=False)),
                ('last_renewed_at', models.DateTimeField(blank=True, null=True)),
            ],
            options={
                'db_table': 'reader',
            },
        ),
        migrations.CreateModel(
            name='BookAuthor',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('author', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='authorships', to='library.author')),
                ('book', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='authorships', to='library.book')),
            ],
            options={
                'db_table': 'book_author',
            },
        ),
        migrations.AddField(
            model_name='book',
            name='authors',
            field=models.ManyToManyField(related_name='books', through='library.BookAuthor', to='library.author'),
        ),
        migrations.CreateModel(
            name='BookCopy',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('inventory_number', models.TextField(unique=True)),
                ('book', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='copies', to='library.book')),
            ],
            options={
                'db_table': 'book_copy',
            },
        ),
        migrations.CreateModel(
            name='Loan',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('issued_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('closed_at', models.DateTimeField(blank=True, null=True)),
                ('close_reason', models.TextField(blank=True, choices=[('returned', 'Возврат'), ('lost', 'Утрата')], null=True)),
                ('copy', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='loans', to='library.bookcopy')),
                ('reader', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='loans', to='library.reader')),
            ],
            options={
                'db_table': 'loan',
            },
        ),
        migrations.CreateModel(
            name='ReadingHall',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.TextField(unique=True)),
                ('name', models.TextField()),
                ('capacity', models.IntegerField()),
            ],
            options={
                'db_table': 'reading_hall',
                'constraints': [models.CheckConstraint(condition=models.Q(('capacity__gt', 0)), name='positive_capacity')],
            },
        ),
        migrations.CreateModel(
            name='ReaderHallPeriod',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('started_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('ended_at', models.DateTimeField(blank=True, null=True)),
                ('entry_reason', models.TextField(choices=[('registration', 'Запись в библиотеку'), ('transfer', 'Перевод')])),
                ('reader', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='periods', to='library.reader')),
                ('hall', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='reader_periods', to='library.readinghall')),
            ],
            options={
                'db_table': 'reader_hall_period',
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='CopyHallPeriod',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('started_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('ended_at', models.DateTimeField(blank=True, null=True)),
                ('end_reason', models.TextField(blank=True, choices=[('transfer', 'Перевод'), ('worn', 'Износ'), ('lost', 'Утрата')], null=True)),
                ('copy', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='periods', to='library.bookcopy')),
                ('hall', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='copy_periods', to='library.readinghall')),
            ],
            options={
                'db_table': 'copy_hall_period',
                'abstract': False,
            },
        ),
        migrations.AddConstraint(
            model_name='bookauthor',
            constraint=models.UniqueConstraint(fields=('author', 'book'), name='unique_authorship'),
        ),
        migrations.AddConstraint(
            model_name='book',
            constraint=models.CheckConstraint(condition=models.Q(('publication_year__gte', 1)), name='valid_year'),
        ),
        migrations.AddConstraint(
            model_name='loan',
            constraint=models.UniqueConstraint(condition=models.Q(('closed_at__isnull', True)), fields=('copy',), name='one_active_loan'),
        ),
        migrations.AddConstraint(
            model_name='loan',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('close_reason__isnull', True), ('closed_at__isnull', True)), models.Q(('close_reason__isnull', False), ('closed_at__gte', models.F('issued_at')), ('closed_at__isnull', False)), _connector='OR'), name='valid_loan_closure'),
        ),
        migrations.AddConstraint(
            model_name='readerhallperiod',
            constraint=models.CheckConstraint(condition=models.Q(('ended_at__isnull', True), ('ended_at__gt', models.F('started_at')), _connector='OR'), name='readerhallperiod_valid_dates'),
        ),
        migrations.AddConstraint(
            model_name='readerhallperiod',
            constraint=models.UniqueConstraint(condition=models.Q(('ended_at__isnull', True)), fields=('reader',), name='one_hall_per_reader'),
        ),
        migrations.AddConstraint(
            model_name='copyhallperiod',
            constraint=models.CheckConstraint(condition=models.Q(('ended_at__isnull', True), ('ended_at__gt', models.F('started_at')), _connector='OR'), name='copyhallperiod_valid_dates'),
        ),
        migrations.AddConstraint(
            model_name='copyhallperiod',
            constraint=models.UniqueConstraint(condition=models.Q(('ended_at__isnull', True)), fields=('copy',), name='one_hall_per_copy'),
        ),
        migrations.AddConstraint(
            model_name='copyhallperiod',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('end_reason__isnull', True), ('ended_at__isnull', True)), models.Q(('end_reason__isnull', False), ('ended_at__isnull', False)), _connector='OR'), name='copy_end_reason_required'),
        ),
    ]
