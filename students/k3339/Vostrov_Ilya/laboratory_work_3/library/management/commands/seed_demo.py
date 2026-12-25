from datetime import timedelta
from random import Random

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from library.models import Author, Book, BookAuthor, Hall, Loan, Reader, ReaderHallPeriod, StockMovement
from library.services import due_date
from library.services import midnight, months_ago, stock

MARKER = 'A-003'
HALLS = [
    ('Основной зал', 40), ('Научный зал', 20), ('Зал художественной литературы', 35),
    ('Зал истории и культуры', 25), ('Зал информационных технологий', 30),
    ('Зал иностранных изданий', 24),
]
BOOKS = [
    ('Евгений Онегин', 'Александр Пушкин', 2020, 'Литература'),
    ('Двенадцать стульев', 'Илья Ильф|Евгений Петров', 2015, 'Литература'),
    ('Капитанская дочка', 'Александр Пушкин', 2020, 'Литература'),
    ('Мёртвые души', 'Николай Гоголь', 2019, 'Литература'),
    ('Герой нашего времени', 'Михаил Лермонтов', 2021, 'Литература'),
    ('Отцы и дети', 'Иван Тургенев', 2022, 'Литература'),
    ('Вишнёвый сад', 'Антон Чехов', 2018, 'Литература'),
    ('Преступление и наказание', 'Фёдор Достоевский', 2020, 'Литература'),
    ('Война и мир', 'Лев Толстой', 2021, 'Литература'),
    ('Анна Каренина', 'Лев Толстой', 2019, 'Литература'),
    ('Собачье сердце', 'Михаил Булгаков', 2023, 'Литература'),
    ('Мастер и Маргарита', 'Михаил Булгаков', 2022, 'Литература'),
    ('Краткая история времени', 'Стивен Хокинг', 2018, 'Наука'),
    ('Космос', 'Карл Саган', 2020, 'Наука'),
    ('Эгоистичный ген', 'Ричард Докинз', 2019, 'Наука'),
    ('Физика невозможного', 'Митио Каку', 2021, 'Наука'),
    ('Математика. Утрата определённости', 'Морис Клайн', 2017, 'Наука'),
    ('История государства Российского', 'Николай Карамзин', 2019, 'История'),
    ('История России', 'Василий Ключевский', 2021, 'История'),
    ('Письма о добром и прекрасном', 'Дмитрий Лихачёв', 2022, 'Культура'),
    ('Поэтика', 'Аристотель', 2018, 'Философия'),
    ('Государь', 'Никколо Макиавелли', 2020, 'История'),
    ('Чистый код', 'Роберт Мартин', 2019, 'Программирование'),
    ('Грокаем алгоритмы', 'Адитья Бхаргава', 2022, 'Программирование'),
    ('Изучаем Python', 'Марк Лутц', 2020, 'Программирование'),
    ('Совершенный код', 'Стив Макконнелл', 2018, 'Программирование'),
    ('Паттерны проектирования', 'Эрих Гамма|Ричард Хелм|Ральф Джонсон|Джон Влиссидес', 2021, 'Программирование'),
    ('1984', 'Джордж Оруэлл', 2020, 'Зарубежная литература'),
    ('Гордость и предубеждение', 'Джейн Остин', 2021, 'Зарубежная литература'),
    ('Маленький принц', 'Антуан де Сент-Экзюпери', 2023, 'Зарубежная литература'),
    ('451 градус по Фаренгейту', 'Рэй Брэдбери', 2022, 'Зарубежная литература'),
    ('Приключения Шерлока Холмса', 'Артур Конан Дойл', 2019, 'Зарубежная литература'),
    ('Слово о полку Игореве', 'Автор неизвестен', 1950, 'Редкие издания'),
]
READERS = [
    ('Анна Учебная', 'primary', False, 18, 0, 0),
    ('Олег Учебный', 'secondary', False, 22, 0, 3),
    ('Мария Учебная', 'higher', True, 35, 1, 6),
    ('Иван Учебный', 'higher', False, 45, 1, 9),
    ('Александр Демонстрационный', 'higher', False, 23, 4, 0),
    ('Дарья Демонстрационная', 'secondary', False, 19, 2, 12),
    ('Максим Демонстрационный', 'higher', True, 38, 1, 24),
    ('София Демонстрационная', 'secondary', False, 17, 3, 38),
    ('Павел Демонстрационный', 'higher', False, 28, 5, 55),
    ('Елена Демонстрационная', 'higher', False, 31, 0, 75),
    ('Никита Демонстрационный', 'secondary', False, 18, 4, 96),
    ('Ольга Демонстрационная', 'higher', False, 42, 2, 110),
]


class Command(BaseCommand):
    help = 'Создаёт читателей, книги, залы и историю за 140 дней (только локально).'

    def create_reader(self, card, passport, details, hall, started, today):
        name, education, degree, age = details[:4]
        reader = Reader.objects.filter(card_number=card).first()
        if reader:
            if reader.passport_number != passport or reader.full_name != name:
                raise CommandError(f'Номер {card} занят другой записью; изменения отменены.')
            return reader, False
        if Reader.objects.filter(passport_number=passport).exists():
            raise CommandError(f'Учебный паспорт {passport} уже занят; изменения отменены.')
        reader = Reader.objects.create(card_number=card, passport_number=passport,
            full_name=name, education=education, has_degree=degree,
            birth_date=months_ago(today, age * 12), address='Демонстрационный адрес',
            phone='0000000000', last_confirmed_at=started)
        ReaderHallPeriod.objects.create(reader=reader, hall=hall, start_at=started, start_reason='register')
        return reader, True

    def create_book(self, cipher, title, authors, year, section):
        book = Book.objects.create(book_cipher=cipher, title=title, publisher='Учебное издательство',
                                   publication_year=year, section=section)
        for order, name in enumerate(authors.split('|'), 1):
            author = Author.objects.filter(full_name=name).order_by('pk').first()
            if not author:
                author = Author.objects.create(full_name=name)
            BookAuthor.objects.create(book=book, author=author, author_order=order)
        return book

    def receive(self, book, hall, quantity, when):
        StockMovement.objects.create(book=book, to_hall=hall, quantity=quantity,
                                     event_type='receive', event_at=when)

    def normalize_ciphers(self):
        changes = []
        for number, (title, _, _, _) in enumerate(BOOKS[2:], 3):
            previous = f'DEMO-B{number - 2:03}'
            current = f'A-{number:03}'
            book = Book.objects.filter(book_cipher=previous).first()
            if book is None:
                continue
            if book.title != title or Book.objects.filter(book_cipher=current).exists():
                raise CommandError(f'Конфликт шифров {previous} и {current}. Изменения отменены.')
            changes.append((book, current))
        for book, cipher in changes:
            book.book_cipher = cipher
            book.save(update_fields=['book_cipher'])
        return len(changes)

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError('Демоданные разрешены только при DEBUG=True.')
        normalized = self.normalize_ciphers()
        if Book.objects.filter(book_cipher=MARKER, title=BOOKS[2][0]).exists():
            self.stdout.write(f'Каталог уже заполнен. Обновлено шифров: {normalized}.')
            return
        reserved = [f'A-{i:03}' for i in range(3, len(BOOKS) + 1)]
        if Book.objects.filter(book_cipher__in=reserved).exists():
            raise CommandError('Шифры каталога заняты. Изменения отменены.')
        today = timezone.localdate()
        start = midnight(today - timedelta(days=140)) + timedelta(hours=9)
        rng = Random(17)
        halls = []
        for number, (name, capacity) in enumerate(HALLS, 1):
            hall = Hall.objects.filter(hall_name=name).order_by('pk').first()
            if not hall:
                while Hall.objects.filter(hall_number=number).exists():
                    number += 1
                hall = Hall.objects.create(hall_number=number, hall_name=name, capacity=capacity)
            halls.append(hall)
        readers = []
        for i, details in enumerate(READERS, 1):
            card = f'DEMO-{i}' if i <= 4 else f'DEMO-NEW-{i - 4:02}'
            passport = f'EXAMPLE-{i}' if i <= 4 else f'EXAMPLE-NEW-{i - 4:02}'
            started = start + timedelta(days=details[5])
            reader, created = self.create_reader(card, passport, details, halls[details[4]], started, today)
            if not created and i > 4:
                raise CommandError('Часть демонстрационных читателей уже существует.')
            readers.append(reader)
            if i == 6:
                transfer = start + timedelta(days=62)
                reader.periods.update(end_at=transfer, end_reason='transfer')
                ReaderHallPeriod.objects.create(
                    reader=reader, hall=halls[3], start_at=transfer, start_reason='transfer',
                )

        books_by_hall = {hall.pk: [] for hall in halls}
        books = []
        for i, (title, authors, year, section) in enumerate(BOOKS, 1):
            cipher = f'A-{i:03}'
            book = Book.objects.filter(book_cipher=cipher).first()
            if book is not None:
                if book.title != title:
                    raise CommandError(f'Шифр {cipher} занят другим изданием.')
                books.append(book)
                continue

            book = self.create_book(cipher, title, authors, year, section)
            books.append(book)
            if section == 'Редкие издания':
                self.receive(book, halls[4], 1, start + timedelta(days=6))
                continue

            primary = max(i - 3, 0) // 5
            secondary = (primary + 1) % len(halls)
            for index, qty in [(primary, 6 + i % 4), (secondary, 5 + i % 3)]:
                self.receive(book, halls[index], qty, start + timedelta(days=i % 7))
                books_by_hall[halls[index].pk].append(book)
            self.receive(book, halls[primary], 2, start + timedelta(days=26 + i % 12))
            StockMovement.objects.create(
                book=book, from_hall=halls[primary], to_hall=halls[secondary],
                quantity=1, event_type='transfer', event_at=start + timedelta(days=58 + i % 14),
            )
            StockMovement.objects.create(
                book=book, from_hall=halls[secondary], quantity=1, event_type='writeoff',
                writeoff_reason='Износ экземпляра', event_at=start + timedelta(days=88 + i % 15),
            )
            self.receive(book, halls[secondary], 1, start + timedelta(days=115 + i % 20))

        soon_day = next(d for d in range(26, 33)
                        if 0 <= (due_date(midnight(today-timedelta(days=d)))-today).days <= 3)
        plans = []
        for i, reader in enumerate(readers):
            for offset in range(9+i%7, 129, 13):
                issued = start + timedelta(days=offset)
                closed = issued + timedelta(days=rng.randint(5, 11))
                if closed.date() < today:
                    plans.append((issued, reader, closed, False))
            for days in (45, soon_day, 2):
                plans.append((midnight(today-timedelta(days=days))+timedelta(hours=10), reader, None, False))
        plans.append((midnight(today-timedelta(days=12))+timedelta(hours=10), readers[4], None, True))
        count = 0
        for issued, reader, closed, rare in sorted(plans, key=lambda p: p[0]):
            period = reader.periods.filter(start_at__lte=issued).filter(
                Q(end_at__isnull=True) | Q(end_at__gt=issued)).order_by('-start_at').first()
            if not period or (period.end_at and (closed is None or closed > period.end_at)):
                continue
            hall = period.hall
            candidates = [books[-1]] if rare and hall.pk == halls[4].pk else (
                [] if rare else list(books_by_hall.get(hall.pk, [])))
            rng.shuffle(candidates)
            for book in candidates:
                # Исторический остаток, не сегодняшний. При одновременных выдачах
                # уже добавленные записи тоже учитываются.
                occupied = Loan.objects.filter(book=book, hall=hall, issued_at__lte=issued).filter(
                    Q(closed_at__isnull=True) | Q(closed_at__gt=issued)).count()
                if stock(book, hall, before=issued+timedelta(microseconds=1)) <= occupied:
                    continue
                if Loan.objects.filter(book=book, reader=reader, issued_at__lte=issued).filter(
                    Q(closed_at__isnull=True) | Q(closed_at__gt=issued)).exists():
                    continue
                Loan.objects.create(book=book, reader=reader, hall=hall, issued_at=issued,
                                    closed_at=closed, close_reason='returned' if closed else '')
                count += 1
                break
        self.stdout.write(self.style.SUCCESS(f'Каталог: {len(books)} книг, {len(halls)} залов. Создано выдач: {count}.'))
