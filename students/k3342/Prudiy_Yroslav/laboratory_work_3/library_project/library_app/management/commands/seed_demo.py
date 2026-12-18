from dateutil.relativedelta import relativedelta
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from library_app import services
from library_app.models import (
    Author, Book, BookCopy, BookLoan, CopyPlacement, Reader, ReaderPlacement, ReadingHall,
)


class Command(BaseCommand):
    help = "Создать учебные данные в пустой библиотеке без добавления пользователей."

    @transaction.atomic
    def handle(self, *args, **options):
        if any(model.objects.exists() for model in (Book, Author, Reader, ReadingHall)):
            raise CommandError("Библиотека уже содержит данные. Ничего не изменено.")
        now = timezone.localtime()
        hall = ReadingHall.objects.create(hall_number="101", name="Художественная литература", capacity=40)
        other = ReadingHall.objects.create(hall_number="102", name="Общий зал", capacity=30)
        book = Book.objects.create(title="Пикник на обочине", publisher="АСТ",
                                   publication_year=2021, section="Фантастика", cipher="ДЕМО-1")
        for name in ("Аркадий Стругацкий", "Борис Стругацкий"):
            book.authors.add(Author.objects.create(full_name=name))

        for i, education in enumerate(Reader.Education.values, start=1):
            reader = Reader.objects.create(
                ticket_number=f"DEMO-{i}", passport=f"TEST-{i}", last_name="Примеров",
                first_name=("Иван", "Олег", "Роман")[i - 1], phone=f"000-{i}",
                address="Учебный адрес", education=education,
                academic_degree="Кандидат наук" if i == 3 else None,
                birth_date=now.date() - relativedelta(years=10 * i + 8),
                registered_at=now - relativedelta(months=(2, 0, 14)[i - 1]),
            )
            ReaderPlacement.objects.create(reader=reader, hall=hall, started_at=reader.registered_at)
            if i == 1:
                borrower = reader

        for i in range(1, 3):
            copy = BookCopy.objects.create(book=book, inventory_number=f"INV-{i}",
                                           acquired_at=now - relativedelta(months=3))
            CopyPlacement.objects.create(copy=copy, hall=hall, started_at=copy.acquired_at)
            if i == 1:
                BookLoan.objects.create(reader=borrower, copy=copy,
                                        issued_at=now - relativedelta(months=1, days=2))
            else:
                services.transfer(copy, other)
        self.stdout.write("Созданы 2 зала, 2 автора, 1 издание, 2 экземпляра, 3 читателя и 1 выдача.")
