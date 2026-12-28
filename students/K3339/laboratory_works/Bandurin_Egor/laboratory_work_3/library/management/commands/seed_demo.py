import secrets
from datetime import datetime, time, timedelta

from dateutil.relativedelta import relativedelta
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from library.models import Author, Book, BookCopy, CopyHallPeriod, Loan, Reader, ReaderHallPeriod, ReadingHall


class Command(BaseCommand):
    help = "Добавить учебный фонд, читателей и историю за прошлый месяц в пустую базу."

    @transaction.atomic
    def handle(self, *args, **options):
        if ReadingHall.objects.exists() or Book.objects.exists() or Reader.objects.exists():
            self.stdout.write("В базе уже есть данные. Записи сохранены без изменений.")
            return
        user_model = get_user_model()
        if user_model.objects.filter(username="librarian").exists():
            raise CommandError("Имя librarian уже занято. Права пользователя сохранены.")
        password = secrets.token_urlsafe(16)
        user_model.objects.create_user(username="librarian", password=password, is_staff=True)

        first = timezone.localdate().replace(day=1) - relativedelta(months=1)
        start = timezone.make_aware(datetime.combine(first, time.min))

        def day(n):
            return start + timedelta(days=n - 1)

        main = ReadingHall.objects.create(number="1", name="Общий зал", capacity=45)
        science = ReadingHall.objects.create(number="2", name="Научный зал", capacity=25)
        novel = Book.objects.create(
            title="Двенадцать стульев", publisher="Азбука", publication_year=2021,
            section="Проза", cipher="П-12",
        )
        novel.authors.add(Author.objects.create(full_name="Илья Ильф"),
                          Author.objects.create(full_name="Евгений Петров"))
        manual = Book.objects.create(
            title="Изучаем Python", publisher="Диалектика", publication_year=2019,
            section="Программирование", cipher="И-01",
        )
        manual.authors.add(Author.objects.create(full_name="Марк Лутц"))
        copies = []
        for n, book in enumerate([novel, novel, manual, manual, manual], 1):
            copy = BookCopy.objects.create(book=book, inventory_number=f"Ф-{n:03}")
            copies.append(copy)
            period = CopyHallPeriod.objects.create(
                copy=copy, hall=main if n <= 2 else science, started_at=day(1 if n < 5 else 7)
            )
            if n == 2:
                period.ended_at = day(10)
                period.end_reason = CopyHallPeriod.End.TRANSFER
                period.save()
                CopyHallPeriod.objects.create(copy=copy, hall=science, started_at=day(10))

        def register(n, first_name, last_name, age, level, hall, since):
            reader = Reader.objects.create(
                ticket_number=f"Б-{n:03}", passport_number=f"ДЕМО-{n:04}",
                first_name=first_name, last_name=last_name,
                birth_date=timezone.localdate() - relativedelta(years=age),
                address=f"Учебная ул., {n}", phone=f"+7000000000{n}",
                education_level=level, has_academic_degree=n == 2,
            )
            ReaderHallPeriod.objects.create(
                reader=reader, hall=hall, started_at=since,
                entry_reason=ReaderHallPeriod.Entry.REGISTRATION,
            )
            return reader

        anna = register(1, "Анна", "Орлова", 19, "secondary", main, day(1) - relativedelta(months=2))
        boris = register(2, "Борис", "Соколов", 40, "higher", science, day(2))
        vera = register(3, "Вера", "Лебедева", 18, "secondary", main, day(5))
        register(4, "Глеб", "Макаров", 23, "higher", main, day(1) - relativedelta(years=2))
        vera.periods.update(ended_at=day(15))
        ReaderHallPeriod.objects.create(
            reader=vera, hall=science, started_at=day(15), entry_reason=ReaderHallPeriod.Entry.TRANSFER
        )
        Loan.objects.create(reader=anna, copy=copies[0], issued_at=day(1))
        Loan.objects.create(reader=boris, copy=copies[2], issued_at=timezone.now() - timedelta(days=2))
        Loan.objects.create(reader=vera, copy=copies[1], issued_at=day(6),
                            closed_at=day(8), close_reason=Loan.Close.RETURNED)
        self.stdout.write(f"Месяц отчёта {first:%Y-%m}. Логин librarian. Пароль {password}")
