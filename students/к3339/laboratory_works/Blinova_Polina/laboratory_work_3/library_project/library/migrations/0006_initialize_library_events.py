from django.db import migrations
from django.utils import timezone
from django.db.models import F


def initialize_library_events(apps, schema_editor):

    BookCopy = apps.get_model('library', 'BookCopy')
    Reader = apps.get_model('library', 'Reader')
    BookLoan = apps.get_model('library', 'BookLoan')

    BookCopyEvent = apps.get_model(
        'library',
        'BookCopyEvent'
    )

    ReaderEvent = apps.get_model(
        'library',
        'ReaderEvent'
    )

    db_alias = schema_editor.connection.alias

    # Единый момент начала исторического учёта.
    initial_time = timezone.now()

    # 1. Перенос информации о завершённых выдачах.
    updated_loans = (
        BookLoan.objects.using(db_alias)
        .filter(returned_at__isnull=False)
        .update(
            closed_at=F('returned_at'),
            close_reason='returned'
        )
    )

    # 2. Начальное состояние библиотечного фонда.
    copy_events = []

    copies = (
        BookCopy.objects.using(db_alias)
        .filter(written_off_at__isnull=True)
        .order_by('id')
    )

    for copy in copies:
        copy_events.append(
            BookCopyEvent(
                book_copy_id=copy.id,
                from_hall_id=None,
                to_hall_id=copy.hall_id,
                event_type='initial',
                event_date=initial_time
            )
        )

    BookCopyEvent.objects.using(db_alias).bulk_create(
        copy_events
    )

    # 3. Начальное состояние читателей.
    reader_events = []

    readers = (
        Reader.objects.using(db_alias)
        .filter(is_active=True)
        .order_by('id')
    )

    for reader in readers:
        reader_events.append(
            ReaderEvent(
                reader_id=reader.id,
                from_hall_id=None,
                to_hall_id=reader.hall_id,
                event_type='initial',
                event_date=initial_time
            )
        )

    ReaderEvent.objects.using(db_alias).bulk_create(
        reader_events
    )

    print(
        f'\nОбновлено завершённых выдач: '
        f'{updated_loans}'
    )

    print(
        f'Создано начальных событий экземпляров: '
        f'{len(copy_events)}'
    )

    print(
        f'Создано начальных событий читателей: '
        f'{len(reader_events)}'
    )

    print(
        f'Начало исторического учёта: '
        f'{initial_time}'
    )


class Migration(migrations.Migration):

    dependencies = [
        ('library', '0005_prepare_library_events'),
    ]

    operations = [
        migrations.RunPython(
            initialize_library_events
        ),
    ]
