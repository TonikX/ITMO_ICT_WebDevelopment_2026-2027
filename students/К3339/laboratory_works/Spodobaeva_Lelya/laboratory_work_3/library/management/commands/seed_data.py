from datetime import datetime, time, timedelta

from dateutil.relativedelta import relativedelta
from django.core.management.base import BaseCommand
from django.db import connection, transaction
from django.utils import timezone

from library import services
from library.models import Author, Book, BookCopy, Reader, ReadingRoom


class Command(BaseCommand):
    help = "Заполняет библиотеку вымышленными данными и событиями для отчёта."

    @transaction.atomic
    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [3150203])

        first_copy = BookCopy.objects.filter(inventory_number="DEMO-LR3-001").first()
        if first_copy:
            month = timezone.localtime(first_copy.received_at).date() + timedelta(days=10)
            self.stdout.write(f"Данные уже добавлены. Месяц отчёта {month:%Y-%m}.")
            return

        month = timezone.localdate().replace(day=1) - relativedelta(months=1)
        start = timezone.make_aware(datetime.combine(month, time(12)))

        rooms = [
            ReadingRoom.objects.create(room_number=f"DEMO-{number}", name=name, capacity=20 + number * 5)
            for number, name in enumerate(("Общий", "Научный", "Исторический", "Литературный"), 1)
        ]
        authors = [
            Author.objects.create(full_name=f"{name} Демонстрационный")
            for name in ("Алексей", "Анна", "Борис", "Вера", "Глеб", "Дарья",
                         "Егор", "Жанна", "Иван", "Кира")
        ]
        titles = (
            "Письма из северного сада", "Тишина над бухтой", "Справочник городских растений",
            "Карта ветров", "Лекции о свете", "История речных мостов", "Четыре лета",
            "Города и гравюры", "Пятый меридиан", "Искусство реставрации", "По следам кометы",
            "Тетрадь натуралиста", "Забытые архивы", "Записки переплётчика", "Маяки северных морей",
        )
        copies = []
        for i, title in enumerate(titles):
            book = Book.objects.create(
                title=title, publisher="Учебное издательство", publication_year=2005 + i,
                section=rooms[i % len(rooms)].name, book_code=f"DEMO-LR3-{i + 1:02}",
            )
            book.authors.add(authors[i % len(authors)], authors[(i + 1) % len(authors)])
            for j in range(4 if i == 1 else 2):
                copies.append(services.receive_copy(
                    book=book, room=rooms[(i + j) % len(rooms)],
                    inventory_number=f"DEMO-LR3-{len(copies) + 1:03}",
                    at=start + timedelta(days=10 if i == 14 else -10),
                ))

        readers = []
        for i in range(15):
            readers.append(services.register_reader(
                room=rooms[i % len(rooms)], card_number=f"DEMO-LR3-{i + 1:02}",
                full_name=f"Учебный Читатель {i + 1:02}", passport_number=f"TEST-LR3-{i + 1:04}",
                birth_date=month - relativedelta(years=16 + i),
                address=f"Учебный город, дом {i + 1}", phone=f"+700000000{i + 1:02}",
                education=Reader.Education.values[i % 3], has_degree=i in (8, 11, 14),
                at=start + timedelta(days=-8 if i < 6 else i % 9),
            ))

        services.issue_loan(reader=readers[0], copy=copies[0], at=start - timedelta(days=2))
        services.issue_loan(reader=readers[1], copy=copies[2], at=start + timedelta(days=4))
        loan = services.issue_loan(reader=readers[2], copy=copies[6], at=start + timedelta(days=2))
        services.return_loan(loan.pk, at=start + timedelta(days=6))
        services.issue_loan(reader=readers[3], copy=copies[9], at=start + timedelta(days=6))
        services.move_copy(copies[5].pk, rooms[1], at=start + timedelta(days=8))
        services.write_off_copy(copies[8].pk, "Износ", at=start + timedelta(days=9))
        services.write_off_copy(copies[9].pk, "Утрата", lost=True, at=start + timedelta(days=11))
        services.change_reader_room(readers[6].pk, rooms[3], at=start + timedelta(days=11))
        services.exclude_reader(readers[9].pk, at=start + timedelta(days=12))
        services.change_reader_room(readers[9].pk, rooms[2], register=True,
                                    at=start + timedelta(days=14))
        self.stdout.write(self.style.SUCCESS(f"Данные добавлены. Месяц отчёта {month:%Y-%m}."))
