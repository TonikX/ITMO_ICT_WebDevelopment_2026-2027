from django.db import migrations


def normalize_reader_education(apps, schema_editor):

    Reader = apps.get_model('library', 'Reader')

    db_alias = schema_editor.connection.alias

    readers = Reader.objects.using(db_alias).filter(
        education='degree'
    )

    updated_count = 0

    for reader in readers:

        if not reader.academic_degree.strip():
            raise RuntimeError(
                f'У читателя ID={reader.pk} '
                'не указано название учёной степени.'
            )

        reader.education = 'higher'

        reader.save(
            using=db_alias,
            update_fields=['education']
        )

        updated_count += 1

    print(
        f'\nНормализовано записей: {updated_count}'
    )


class Migration(migrations.Migration):

    dependencies = [
        ('library', '0007_finalize_library_events'),
    ]

    operations = [
        migrations.RunPython(
            normalize_reader_education
        ),
    ]
