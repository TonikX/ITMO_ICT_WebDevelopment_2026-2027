from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.utils import timezone

from library import services
from library.models import Book, BookCopy, BookLoan, Reader, ReadingHall


class Command(BaseCommand):
    help = "Добавляет дополнительный синтетический набор для демонстрации ЛР4."

    def add_arguments(self, parser):
        parser.add_argument("--confirm-demo", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        if (
            connection.settings_dict["NAME"] != "library_lr4_demo"
            or not options["confirm_demo"]
        ):
            raise CommandError(
                "Используйте только БД library_lr4_demo и флаг --confirm-demo."
            )

        try:
            halls = {
                "Д-01": ReadingHall.objects.get(hall_number="Д-01"),
                "Д-02": ReadingHall.objects.get(hall_number="Д-02"),
            }
        except ReadingHall.DoesNotExist as error:
            raise CommandError(
                "Сначала запустите seed_demo на пустой базе ЛР4."
            ) from error

        book_specs = [
            {
                "cipher": "EXTRA-G2",
                "title": "Справочник учебной географии",
                "authors": "Учебный автор Г",
                "publisher": "Демонстрационное издательство",
                "year": 2022,
                "section": "География",
            },
            {
                "cipher": "EXTRA-A2",
                "title": "Введение в астрономию",
                "authors": "Учебный автор Д",
                "publisher": "Демонстрационное издательство",
                "year": 2021,
                "section": "Астрономия",
            },
            {
                "cipher": "EXTRA-S2",
                "title": "Основы библиотечного дела",
                "authors": "Учебный автор Е",
                "publisher": "Демонстрационное издательство",
                "year": 2025,
                "section": "Справочная литература",
            },
        ]

        books = {}
        for spec in book_specs:
            cipher = spec["cipher"]
            defaults = {key: value for key, value in spec.items() if key != "cipher"}
            book, _ = Book.objects.get_or_create(cipher=cipher, defaults=defaults)
            books[cipher] = book

        reader_specs = [
            ("EXTRA-R01", "EXTRA-ID-01", "secondary", 22, ""),
            ("EXTRA-R02", "EXTRA-ID-02", "higher", 31, ""),
            ("EXTRA-R03", "EXTRA-ID-03", "higher", 44, "Кандидат наук"),
            ("EXTRA-R04", "EXTRA-ID-04", "primary", 16, ""),
            ("EXTRA-R05", "EXTRA-ID-05", "secondary", 55, ""),
        ]

        readers = {}
        for index, (ticket, passport, education, age, degree) in enumerate(
            reader_specs
        ):
            reader = Reader.objects.filter(ticket_number=ticket).first()

            if reader is None:
                reader = services.register_reader(
                    hall=halls["Д-01"] if index % 2 == 0 else halls["Д-02"],
                    ticket_number=ticket,
                    last_name="Демонстрационный",
                    first_name=f"Читатель {index + 4}",
                    passport=passport,
                    birth_date=services.subtract_months(
                        timezone.localdate(), age * 12
                    ),
                    address=f"Учебный адрес {index + 1}",
                    phone=f"000-EXTRA-{index + 1:02}",
                    education=education,
                    academic_degree=degree,
                )

            readers[ticket] = reader

        copy_specs = [
            ("EXTRA-C01", "EXTRA-G2", "Д-01"),
            ("EXTRA-C02", "EXTRA-G2", "Д-02"),
            ("EXTRA-C03", "EXTRA-A2", "Д-01"),
            ("EXTRA-C04", "EXTRA-S2", "Д-01"),
            ("EXTRA-C05", "EXTRA-S2", "Д-02"),
            ("EXTRA-C06", "EXTRA-S2", "Д-01"),
        ]

        copies = {}
        for inventory_number, cipher, hall_number in copy_specs:
            copy = BookCopy.objects.filter(
                inventory_number=inventory_number
            ).first()

            if copy is None:
                copy = services.receive_book_copy(
                    book=books[cipher],
                    hall=halls[hall_number],
                    inventory_number=inventory_number,
                )

            copies[inventory_number] = copy

        # Старая активная выдача нужна для демонстрации аналитики просрочки.
        overdue_copy = copies["EXTRA-C01"]
        overdue_reader = readers["EXTRA-R01"]

        if not BookLoan.objects.filter(
            book_copy=overdue_copy, reader=overdue_reader
        ).exists():
            services.issue_book_copy(
                copy_id=overdue_copy.pk,
                reader_id=overdue_reader.pk,
            )
            loan = BookLoan.objects.get(
                book_copy=overdue_copy,
                reader=overdue_reader,
                closed_at__isnull=True,
            )
            loan.issued_at = timezone.now() - timedelta(days=45)
            loan.save(update_fields=["issued_at"])

        # Ещё одна активная выдача — для показа обычного сценария возврата.
        current_copy = copies["EXTRA-C04"]
        current_reader = readers["EXTRA-R02"]

        if not BookLoan.objects.filter(
            book_copy=current_copy, reader=current_reader
        ).exists():
            services.issue_book_copy(
                copy_id=current_copy.pk,
                reader_id=current_reader.pk,
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Дополнительные демонстрационные записи добавлены."
            )
        )