from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.utils import timezone

from library import services
from library.models import Book, BookCopy, Reader, ReadingHall


class Command(BaseCommand):
    help = 'Добавляет учебные записи в отдельную базу library_lr4_demo.'

    def add_arguments(self, parser):
        parser.add_argument('--confirm-demo', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        if connection.settings_dict['NAME'] != 'library_lr4_demo' or not options['confirm_demo']:
            raise CommandError('Используйте отдельную БД library_lr4_demo и флаг --confirm-demo.')
        if any(model.objects.exists() for model in (Book, BookCopy, Reader, ReadingHall)):
            raise CommandError('Команда рассчитана на пустую демонстрационную базу.')
        halls = [
            ReadingHall.objects.create(hall_number='Д-01', name='Основной зал', capacity=36),
            ReadingHall.objects.create(hall_number='Д-02', name='Зал редких изданий', capacity=14),
        ]
        books = [
            Book.objects.create(title='Атлас вымышленных островов', authors='Учебный автор А',
                                publisher='Учебное издательство', year=2024, section='География', cipher='DEMO-G1'),
            Book.objects.create(title='Каталог городских обсерваторий', authors='Учебный автор Б',
                                publisher='Учебное издательство', year=2023, section='Астрономия', cipher='DEMO-A1'),
            Book.objects.create(title='История книжной графики', authors='Учебный автор В',
                                publisher='Учебное издательство', year=2025, section='Искусство', cipher='DEMO-I1'),
        ]
        readers = []
        for i, (education, years, degree) in enumerate([
            ('secondary', 18, ''), ('higher', 28, ''), ('higher', 38, 'Кандидат наук'),
        ], start=1):
            values = {
                'hall': halls[(i - 1) % len(halls)],
                'ticket_number': f'DEMO-R{i:02}',
                'last_name': 'Учебный',
                'first_name': f'Читатель {i}',
                'passport': f'DEMO-ID-{i:02}',
                'birth_date': services.subtract_months(timezone.localdate(), years * 12),
                'address': f'Учебный адрес {i}',
                'phone': f'000-{i:03}',
                'education': education,
                'academic_degree': degree,
            }
            readers.append(services.register_reader(**values))
        copies = [
            services.receive_book_copy(book=books[book], hall=halls[hall], inventory_number=f'DEMO-C{i:02}')
            for i, (book, hall) in enumerate([(0, 0), (0, 1), (0, 1), (1, 0), (2, 1), (2, 1)], start=1)
        ]
        services.issue_book_copy(copy_id=copies[3].pk, reader_id=readers[0].pk)
        self.stdout.write(self.style.SUCCESS('Демонстрационные записи созданы.'))
