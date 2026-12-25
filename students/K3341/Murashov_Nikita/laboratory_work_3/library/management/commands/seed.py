import os
import secrets
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from library import services
from library.models import Book, BookCopy, ReaderCard, ReadingHall, User


def _pwd(env_name: str) -> str:
    return os.environ.get(env_name) or secrets.token_urlsafe(10)


class Command(BaseCommand):
    help = "Заполняет БД ЛР3 демонстрационными данными (повторный запуск идемпотентен)."

    def handle(self, *args, **options):
        now = timezone.now()
        today = timezone.localdate()
        created_creds = []

        # 1. Библиотекарь (суперпользователь)
        if not User.objects.filter(username="librarian").exists():
            lib_pwd = _pwd("SEED_LIBRARIAN_PASSWORD")
            User.objects.create_superuser(
                username="librarian",
                email="librarian@library.local",
                password=lib_pwd,
                first_name="Ольга",
                last_name="Библиотекарева",
                role=User.Role.LIBRARIAN,
            )
            created_creds.append(f"librarian / {lib_pwd} (библиотекарь)")

        # 2. Читальные залы
        halls_spec = [
            (1, "Общий зал художественной литературы", 40),
            (2, "Зал точных наук и информатики", 25),
            (3, "Зал редкой книги", 12),
        ]
        halls = {}
        for num, name, cap in halls_spec:
            hall, _ = ReadingHall.objects.get_or_create(
                number=num, defaults={"name": name, "capacity": cap}
            )
            halls[num] = hall

        # 3. Книги и экземпляры
        books_spec = [
            ("Война и мир", "Л. Н. Толстой", "АСТ", 2020, "Художественная", "84.2-Т52", [(1, "INV-001"), (1, "INV-002"), (2, "INV-003")]),
            ("Искусство программирования", "Д. Кнут", "Вильямс", 2019, "Информатика", "32.97-К53", [(2, "INV-004"), (2, "INV-005")]),
            ("Чистая архитектура", "Р. Мартин", "Питер", 2021, "Информатика", "32.97-М29", [(2, "INV-006")]),
            ("Рукопись XV века", "Неизвестный автор", "Архив", 1985, "Редкий фонд", "63.3-Р85", [(3, "INV-007")]),
        ]
        copies = {}
        for title, author, pub, year, section, cipher, copy_list in books_spec:
            book, _ = Book.objects.get_or_create(
                cipher=cipher,
                defaults={
                    "title": title,
                    "author": author,
                    "publisher": pub,
                    "year": year,
                    "section": section,
                },
            )
            for hall_num, inv in copy_list:
                copy = BookCopy.objects.filter(inventory_number=inv).first()
                if not copy:
                    copy = services.receive_copy(
                        book=book,
                        inventory_number=inv,
                        hall=halls[hall_num],
                        moved_at=now - timedelta(days=90),
                        note="Начальное поступление",
                    )
                copies[inv] = copy

        # 4. Читатели (разный возраст, образование, степень, даты записи)
        reader_pwd = _pwd("SEED_READER_PASSWORD")
        readers_spec = [
            # username, first, last, ticket, passport, birth_date, edu, degree, hall, days_ago
            ("ivanov", "Иван", "Иванов", "T-1001", "4010 100001", date(today.year - 18, 4, 12), ReaderCard.Education.SECONDARY, False, 1, 10),
            ("petrova", "Мария", "Петрова", "T-1002", "4012 100002", date(today.year - 26, 7, 5), ReaderCard.Education.HIGHER, True, 2, 60),
            ("sidorov", "Пётр", "Сидоров", "T-1003", "4015 100003", date(today.year - 19, 11, 20), ReaderCard.Education.PRIMARY, False, 2, 5),
            ("kuznetsova", "Анна", "Кузнецова", "T-1004", "4009 100004", date(today.year - 35, 2, 8), ReaderCard.Education.HIGHER, True, 3, 400),
        ]
        readers = {}
        for uname, first, last, ticket, passport, bdate, edu, degree, hall_num, days_ago in readers_spec:
            user, u_created = User.objects.get_or_create(
                username=uname,
                defaults={"first_name": first, "last_name": last, "role": User.Role.READER},
            )
            if u_created:
                user.set_password(reader_pwd)
                user.save()
                created_creds.append(f"{uname} / {reader_pwd} (читатель {ticket})")
            card = ReaderCard.objects.filter(ticket_number=ticket).first()
            if not card:
                card = ReaderCard.objects.create(
                    user=user,
                    ticket_number=ticket,
                    passport_number=passport,
                    birth_date=bdate,
                    address="г. Санкт-Петербург",
                    phone="+7-900-000-00-00",
                    education=edu,
                    has_academic_degree=degree,
                )
                services.enroll_reader(reader=card, hall=halls[hall_num], opened_at=now - timedelta(days=days_ago))
            readers[ticket] = card

        # 5. Выдачи: свежая + просроченная (> 1 месяца) + редкая книга (<= 2 экз.)
        loans_spec = [
            ("INV-001", "T-1001", now - timedelta(days=7)),   # свежая
            ("INV-004", "T-1002", now - timedelta(days=45)),  # просроченная (> мес.) и редкая (2 экз.)
            ("INV-006", "T-1003", now - timedelta(days=10)),  # редкая (1 экз.)
            ("INV-007", "T-1004", now - timedelta(days=50)),  # просроченная и редкая (1 экз.)
        ]
        for inv, ticket, issued_at in loans_spec:
            copy = copies[inv]
            if not copy.loans.filter(closed_at__isnull=True).exists():
                services.issue_loan(copy=copy, reader=readers[ticket], issued_at=issued_at)

        self.stdout.write(self.style.SUCCESS("Демо-данные ЛР3 готовы."))
        for line in created_creds:
            self.stdout.write(f"Создан пользователь: {line}")
