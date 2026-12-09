
from django.db import migrations


def migrate_book_copies(apps, schema_editor):
    BookCopy = apps.get_model('library', 'BookCopy')
    BookLoan = apps.get_model('library', 'BookLoan')

    db_alias = schema_editor.connection.alias

    copies = BookCopy.objects.using(db_alias)
    loans = BookLoan.objects.using(db_alias)

    old_copies = list(copies.order_by('id'))
    copies_by_group = {}

    inventory_counter = 1

    for old_copy in old_copies:
        quantity = old_copy.quantity

        if quantity < 0:
            raise RuntimeError(
                f'Некорректное количество: {old_copy.id}'
            )

        group = (old_copy.book_id, old_copy.hall_id)
        copies_by_group[group] = []

        if quantity == 0:
            old_copy.delete(using=db_alias)
            continue

        for index in range(quantity):
            inventory_number = f'INV-{inventory_counter:06d}'
            inventory_counter += 1

            if index == 0:
                old_copy.inventory_number = inventory_number
                old_copy.quantity = 1

                old_copy.save(
                    using=db_alias,
                    update_fields=[
                        'inventory_number',
                        'quantity'
                    ]
                )

                copy_id = old_copy.id

            else:
                new_copy = copies.create(
                    book_id=old_copy.book_id,
                    hall_id=old_copy.hall_id,
                    quantity=1,
                    inventory_number=inventory_number
                )

                copy_id = new_copy.id

            copies_by_group[group].append(copy_id)

    occupied_periods = {}

    for loan in loans.order_by('issued_at', 'id'):
        group = (loan.book_id, loan.hall_id)
        available_ids = copies_by_group.get(group, [])

        if (
            loan.returned_at is not None
            and loan.returned_at < loan.issued_at
        ):
            raise RuntimeError(
                f'Некорректные даты выдачи {loan.id}'
            )

        selected_copy_id = None

        for copy_id in available_ids:
            periods = occupied_periods.get(copy_id, [])

            has_overlap = any(
                (
                    end is None
                    or loan.issued_at < end
                )
                and (
                    loan.returned_at is None
                    or start < loan.returned_at
                )
                for start, end in periods
            )

            if not has_overlap:
                selected_copy_id = copy_id
                break

        if selected_copy_id is None:
            raise RuntimeError(
                f'Не найден экземпляр для выдачи {loan.id}'
            )

        loan.book_copy_id = selected_copy_id
        loan.save(
            using=db_alias,
            update_fields=['book_copy']
        )

        occupied_periods.setdefault(
            selected_copy_id, []
        ).append(
            (loan.issued_at, loan.returned_at)
        )

    # 3. Проверяем результат преобразования.
    if loans.filter(book_copy__isnull=True).exists():
        raise RuntimeError(
            'Не все выдачи привязаны к экземплярам'
        )

    if copies.filter(inventory_number__isnull=True).exists():
        raise RuntimeError(
            'Не все экземпляры имеют инвентарные номера'
        )

    print(f'Создано экземпляров: {copies.count()}')
    print(f'Перенесено выдач: {loans.count()}')


class Migration(migrations.Migration):

    dependencies = [
        ('library', '0002_prepare_book_copies'),
    ]

    operations = [
        migrations.RunPython(migrate_book_copies),
    ]
