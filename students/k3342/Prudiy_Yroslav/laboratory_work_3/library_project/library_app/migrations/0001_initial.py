import django.contrib.postgres.constraints
import django.contrib.postgres.fields.ranges
from django.contrib.postgres.operations import BtreeGistExtension
from django.db import migrations, models
import django.db.models.deletion
import django.db.models.expressions
import django.utils.timezone


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        BtreeGistExtension(),
        migrations.CreateModel(
            name='Author',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=200)),
            ],
            options={
                'db_table': 'author',
            },
        ),
        migrations.CreateModel(
            name='Book',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=300)),
                ('publisher', models.CharField(max_length=200)),
                ('publication_year', models.SmallIntegerField()),
                ('section', models.CharField(max_length=120)),
                ('cipher', models.CharField(max_length=50, unique=True)),
            ],
            options={
                'db_table': 'book',
            },
        ),
        migrations.CreateModel(
            name='BookAuthor',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ],
            options={
                'db_table': 'book_author',
            },
        ),
        migrations.CreateModel(
            name='BookCopy',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('inventory_number', models.CharField(max_length=50, unique=True)),
                ('acquired_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('written_off_at', models.DateTimeField(blank=True, null=True)),
                ('write_off_reason', models.CharField(blank=True, max_length=120, null=True)),
            ],
            options={
                'db_table': 'book_copy',
            },
        ),
        migrations.CreateModel(
            name='BookLoan',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('issued_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('returned_at', models.DateTimeField(blank=True, null=True)),
                ('closed_at', models.DateTimeField(blank=True, null=True)),
                ('close_reason', models.CharField(blank=True, choices=[('returned', 'Возврат'), ('lost', 'Потеря'), ('written_off', 'Списание')], max_length=20, null=True)),
            ],
            options={
                'db_table': 'book_loan',
            },
        ),
        migrations.CreateModel(
            name='CopyPlacement',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('started_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('ended_at', models.DateTimeField(blank=True, null=True)),
            ],
            options={
                'db_table': 'copy_placement',
            },
        ),
        migrations.CreateModel(
            name='Reader',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ticket_number', models.CharField(max_length=30, unique=True)),
                ('last_name', models.CharField(max_length=50)),
                ('first_name', models.CharField(max_length=50)),
                ('middle_name', models.CharField(blank=True, max_length=50, null=True)),
                ('passport', models.CharField(max_length=20, unique=True)),
                ('birth_date', models.DateField()),
                ('address', models.CharField(max_length=300)),
                ('phone', models.CharField(max_length=30)),
                ('education', models.CharField(choices=[('primary', 'Начальное'), ('secondary', 'Среднее'), ('higher', 'Высшее')], max_length=20)),
                ('academic_degree', models.CharField(blank=True, max_length=100, null=True)),
                ('registered_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('last_reregistered_at', models.DateTimeField(blank=True, null=True)),
                ('excluded_at', models.DateTimeField(blank=True, null=True)),
            ],
            options={
                'db_table': 'reader',
            },
        ),
        migrations.CreateModel(
            name='ReaderPlacement',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('started_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('ended_at', models.DateTimeField(blank=True, null=True)),
            ],
            options={
                'db_table': 'reader_placement',
            },
        ),
        migrations.CreateModel(
            name='ReadingHall',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('hall_number', models.CharField(max_length=20, unique=True)),
                ('name', models.CharField(max_length=120)),
                ('capacity', models.IntegerField()),
            ],
            options={
                'db_table': 'reading_hall',
            },
        ),
        migrations.AddConstraint(
            model_name='readinghall',
            constraint=models.CheckConstraint(check=models.Q(('capacity__gt', 0)), name='hall_positive_capacity'),
        ),
        migrations.AddField(
            model_name='readerplacement',
            name='hall',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='reader_placements', to='library_app.readinghall'),
        ),
        migrations.AddField(
            model_name='readerplacement',
            name='reader',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='placements', to='library_app.reader'),
        ),
        migrations.AddConstraint(
            model_name='reader',
            constraint=models.CheckConstraint(check=models.Q(('education__in', ['primary', 'secondary', 'higher'])), name='reader_education'),
        ),
        migrations.AddConstraint(
            model_name='reader',
            constraint=models.CheckConstraint(check=models.Q(('last_reregistered_at__gte', django.db.models.expressions.F('registered_at'))), name='reader_registration_order'),
        ),
        migrations.AddConstraint(
            model_name='reader',
            constraint=models.CheckConstraint(check=models.Q(('excluded_at__gte', django.db.models.expressions.F('registered_at')), ('excluded_at__gte', django.db.models.expressions.F('last_reregistered_at'))), name='reader_exclusion_order'),
        ),
        migrations.AddField(
            model_name='copyplacement',
            name='copy',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='placements', to='library_app.bookcopy'),
        ),
        migrations.AddField(
            model_name='copyplacement',
            name='hall',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='copy_placements', to='library_app.readinghall'),
        ),
        migrations.AddField(
            model_name='bookloan',
            name='copy',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='loans', to='library_app.bookcopy'),
        ),
        migrations.AddField(
            model_name='bookloan',
            name='reader',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='loans', to='library_app.reader'),
        ),
        migrations.AddField(
            model_name='bookcopy',
            name='book',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='copies', to='library_app.book'),
        ),
        migrations.AddField(
            model_name='bookauthor',
            name='author',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='library_app.author'),
        ),
        migrations.AddField(
            model_name='bookauthor',
            name='book',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='library_app.book'),
        ),
        migrations.AddField(
            model_name='book',
            name='authors',
            field=models.ManyToManyField(related_name='books', through='library_app.BookAuthor', to='library_app.Author'),
        ),
        migrations.AddConstraint(
            model_name='readerplacement',
            constraint=models.CheckConstraint(check=models.Q(('ended_at__gt', django.db.models.expressions.F('started_at'))), name='reader_period_order'),
        ),
        migrations.AddConstraint(
            model_name='readerplacement',
            constraint=django.contrib.postgres.constraints.ExclusionConstraint(expressions=[('reader', '='), (django.db.models.expressions.Func(django.db.models.expressions.F('started_at'), django.db.models.expressions.F('ended_at'), function='TSTZRANGE', output_field=django.contrib.postgres.fields.ranges.DateTimeRangeField()), '&&')], name='reader_period_no_overlap'),
        ),
        migrations.AddConstraint(
            model_name='copyplacement',
            constraint=models.CheckConstraint(check=models.Q(('ended_at__gt', django.db.models.expressions.F('started_at'))), name='copy_period_order'),
        ),
        migrations.AddConstraint(
            model_name='copyplacement',
            constraint=django.contrib.postgres.constraints.ExclusionConstraint(expressions=[('copy', '='), (django.db.models.expressions.Func(django.db.models.expressions.F('started_at'), django.db.models.expressions.F('ended_at'), function='TSTZRANGE', output_field=django.contrib.postgres.fields.ranges.DateTimeRangeField()), '&&')], name='copy_period_no_overlap'),
        ),
        migrations.AddConstraint(
            model_name='bookloan',
            constraint=models.UniqueConstraint(condition=models.Q(('closed_at__isnull', True)), fields=('copy',), name='one_open_loan_per_copy'),
        ),
        migrations.AddConstraint(
            model_name='bookloan',
            constraint=models.CheckConstraint(check=models.Q(('closed_at__gte', django.db.models.expressions.F('issued_at'))), name='loan_order'),
        ),
        migrations.AddConstraint(
            model_name='bookloan',
            constraint=models.CheckConstraint(check=models.Q(models.Q(('close_reason__isnull', True), ('closed_at__isnull', True), ('returned_at__isnull', True)), models.Q(('close_reason__isnull', False), ('closed_at__isnull', False), models.Q(models.Q(('close_reason', 'returned'), ('returned_at__gte', django.db.models.expressions.F('issued_at')), ('returned_at__isnull', False), ('returned_at__lte', django.db.models.expressions.F('closed_at'))), models.Q(('close_reason__in', ['lost', 'written_off']), ('returned_at__isnull', True)), _connector='OR')), _connector='OR'), name='loan_closure'),
        ),
        migrations.AddConstraint(
            model_name='bookcopy',
            constraint=models.CheckConstraint(check=models.Q(models.Q(('write_off_reason__isnull', True), ('written_off_at__isnull', True)), models.Q(('write_off_reason__isnull', False), ('written_off_at__gte', django.db.models.expressions.F('acquired_at')), ('written_off_at__isnull', False)), _connector='OR'), name='copy_write_off'),
        ),
        migrations.AddConstraint(
            model_name='bookauthor',
            constraint=models.UniqueConstraint(fields=('book', 'author'), name='unique_book_author'),
        ),
        migrations.AddConstraint(
            model_name='book',
            constraint=models.CheckConstraint(check=models.Q(('publication_year__gt', 0)), name='book_positive_year'),
        ),
    ]
