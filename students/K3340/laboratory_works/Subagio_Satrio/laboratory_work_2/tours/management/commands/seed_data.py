"""Команда заполнения базы демонстрационными данными.

Запуск:
    python manage.py seed_data

Создаёт:
    * суперпользователя admin / admin12345
    * 3 сотрудников (is_staff) — «учителя»/менеджеры
    * 6 обычных пользователей
    * 8 туров в 5 странах
    * 14 бронирований (часть подтверждена, часть ожидает)
    * 13 отзывов с рейтингами 1–10

Команда идемпотентна: повторный запуск не создаёт дубликатов
(используется get_or_create и проверка существования).
"""

from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from tours.models import Reservation, Review, Tour

User = get_user_model()


class Command(BaseCommand):
    help = 'Заполняет базу демонстрационными данными для ЛР2'

    def handle(self, *args, **options):
        self.stdout.write('Создание пользователей...')
        admin = self._user(
            'admin', 'Админ', 'Системный', is_superuser=True, is_staff=True,
            nationality='Россия', passport_number='4500 000001',
            home_address='г. Москва, ул. Ленина, 1',
        )
        staff1 = self._user(
            'manager_anna', 'Анна', 'Иванова', is_staff=True,
            nationality='Россия', passport_number='4501 111111',
            home_address='г. Москва, ул. Тверская, 10',
        )
        staff2 = self._user(
            'manager_oleg', 'Олег', 'Петров', is_staff=True,
            nationality='Россия', passport_number='4502 222222',
            home_address='г. Санкт-Петербург, Невский пр., 25',
        )

        clients = [
            self._user('budi', 'Буди', 'Сантосо', nationality='Индонезия',
                       passport_number='A1234567', home_address='г. Джакарта, ул. Судирман, 5'),
            self._user('ani', 'Ани', 'Видодо', nationality='Индонезия',
                       passport_number='A7654321', home_address='г. Бандунг, ул. Азия, 12'),
            self._user('ivan', 'Иван', 'Сидоров', nationality='Россия',
                       passport_number='4503 333333', home_address='г. Казань, ул. Баумана, 7'),
            self._user('maria', 'Мария', 'Кузнецова', nationality='Россия',
                       passport_number='4504 444444', home_address='г. Сочи, ул. Морская, 3'),
            self._user('alex', 'Алексей', 'Смирнов', nationality='Россия',
                       passport_number='4505 555555', home_address='г. Москва, пр. Мира, 88'),
            self._user('elena', 'Елена', 'Волкова', nationality='Россия',
                       passport_number='4506 666666', home_address='г. Екатеринбург, ул. Мира, 2'),
        ]

        self.stdout.write('Создание туров...')
        today = date.today()
        tours_data = [
            {
                'name': 'Солнечная Анталия',
                'agency': 'SunTravel',
                'country': 'TR',
                'description': 'Пляжный отдых на средиземноморском побережье. '
                               'Отель 5*, всё включено, собственный пляж.',
                'start_date': today + timedelta(days=20),
                'end_date': today + timedelta(days=34),
                'payment_terms': 'Предоплата 30%, остаток за 7 дней до выезда.',
                'price': Decimal('89000.00'),
            },
            {
                'name': 'Пирамиды и Нил',
                'agency': 'EastWay',
                'country': 'EG',
                'description': 'Экскурсионный тур: Каир, Гиза, круиз по Нилу. '
                               'Все экскурсии включены в стоимость.',
                'start_date': today + timedelta(days=35),
                'end_date': today + timedelta(days=45),
                'payment_terms': 'Полная оплата при бронировании.',
                'price': Decimal('112000.00'),
            },
            {
                'name': 'Римские каникулы',
                'agency': 'EuroTrip',
                'country': 'IT',
                'description': 'Рим, Флоренция, Венеция. Отели 4*, '
                               'переезды между городами включены.',
                'start_date': today + timedelta(days=50),
                'end_date': today + timedelta(days=60),
                'payment_terms': 'Предоплата 50%, остаток за 14 дней.',
                'price': Decimal('134500.00'),
            },
            {
                'name': 'Токио и Киото',
                'agency': 'AsiaDiscover',
                'country': 'JP',
                'description': 'Знакомство с Японией: неоновый Токио, '
                               'древний Киото, гора Фудзи.',
                'start_date': today + timedelta(days=70),
                'end_date': today + timedelta(days=84),
                'payment_terms': 'Предоплата 40%, остаток за 21 день.',
                'price': Decimal('198000.00'),
            },
            {
                'name': 'Пхукет: тропический рай',
                'agency': 'SunTravel',
                'country': 'TH',
                'description': 'Отдых на острове Пхукет. Виллы у моря, '
                               'тайская кухня, снорклинг.',
                'start_date': today + timedelta(days=25),
                'end_date': today + timedelta(days=39),
                'payment_terms': 'Предоплата 25%, остаток за 10 дней.',
                'price': Decimal('96000.00'),
            },
            {
                'name': 'Стамбул на выходные',
                'agency': 'SunTravel',
                'country': 'TR',
                'description': 'Короткий тур на 4 дня: Голубая мечеть, '
                               'Айя-София, Гранд-базар.',
                'start_date': today + timedelta(days=12),
                'end_date': today + timedelta(days=15),
                'payment_terms': 'Полная оплата при бронировании.',
                'price': Decimal('42000.00'),
            },
            {
                'name': 'Венеция и острова',
                'agency': 'EuroTrip',
                'country': 'IT',
                'description': 'Венеция, Мурано, Бурано. Прогулки на гондоле '
                               'и дегустация местных вин.',
                'start_date': today + timedelta(days=40),
                'end_date': today + timedelta(days=47),
                'payment_terms': 'Предоплата 50%, остаток за 14 дней.',
                'price': Decimal('78000.00'),
            },
            {
                'name': 'Красное море: дайвинг',
                'agency': 'EastWay',
                'country': 'EG',
                'description': 'Дайвинг-тур для сертифицированных ныряльщиков. '
                               '10 погружений, проживание на лайвеборде.',
                'start_date': today + timedelta(days=55),
                'end_date': today + timedelta(days=62),
                'payment_terms': 'Предоплата 60%, остаток за 7 дней.',
                'price': Decimal('156000.00'),
            },
        ]

        tours = []
        for data in tours_data:
            tour, _ = Tour.objects.get_or_create(
                name=data['name'],
                defaults=data,
            )
            tours.append(tour)

        self.stdout.write('Создание бронирований...')
        reservations_data = [
            (clients[0], tours[0], 2, 'confirmed'),
            (clients[1], tours[0], 3, 'confirmed'),
            (clients[2], tours[1], 2, 'confirmed'),
            (clients[3], tours[2], 2, 'pending'),
            (clients[4], tours[3], 1, 'confirmed'),
            (clients[5], tours[4], 4, 'confirmed'),
            (clients[0], tours[5], 2, 'confirmed'),
            (clients[1], tours[6], 2, 'pending'),
            (clients[2], tours[7], 1, 'confirmed'),
            (clients[3], tours[0], 2, 'cancelled'),
            (clients[4], tours[1], 3, 'confirmed'),
            (clients[5], tours[2], 2, 'confirmed'),
            (clients[0], tours[3], 2, 'pending'),
            (clients[1], tours[4], 3, 'confirmed'),
        ]
        for user, tour, people, status in reservations_data:
            Reservation.objects.get_or_create(
                user=user,
                tour=tour,
                defaults={'people_count': people, 'status': status},
            )

        self.stdout.write('Создание отзывов...')
        reviews_data = [
            (tours[0], clients[0], 3, 9, 'impression',
             'Отличный отель, море тёплое. Всё понравилось!'),
            (tours[0], clients[1], 5, 8, 'service',
             'Сервис на уровне, но заселение задержали на час.'),
            (tours[1], clients[2], 4, 10, 'impression',
             'Пирамиды впечатляют. Гид очень грамотный.'),
            (tours[2], clients[3], 2, 7, 'other',
             'Города красивые, но переезды утомляют.'),
            (tours[3], clients[4], 1, 10, 'impression',
             'Япония превзошла все ожидания!'),
            (tours[4], clients[5], 3, 9, 'impression',
             'Пхукет — рай. Вилла прямо у моря.'),
            (tours[4], clients[0], 4, 8, 'service',
             'Кухня потрясающая, персонал приветливый.'),
            (tours[5], clients[0], 6, 8, 'impression',
             'Отличный вариант на выходные. Успели всё.'),
            (tours[6], clients[1], 2, 9, 'impression',
             'Венеция сказочная, особенно Мурано.'),
            (tours[7], clients[2], 3, 10, 'impression',
             'Дайвинг на высоте. Инструкторы профессионалы.'),
            (tours[1], clients[4], 5, 6, 'service',
             'Экскурсии хорошие, но отель слабоват.'),
            (tours[3], clients[3], 2, 9, 'other',
             'Дорого, но оно того стоит.'),
            (tours[5], clients[5], 3, 7, 'service',
             'Понравилось, но хотелось бы больше свободного времени.'),
        ]
        for tour, author, rating, rtype, text in [
            (t, a, r, rt, tx) for (t, a, _d, r, rt, tx) in reviews_data
        ]:
            Review.objects.get_or_create(
                tour=tour,
                author=author,
                defaults={
                    'tour_date': tour.start_date,
                    'text': text,
                    'comment_type': rtype,
                    'rating': rating,
                },
            )

        self.stdout.write(self.style.SUCCESS(
            f'Готово. Пользователей: {User.objects.count()}, '
            f'туров: {Tour.objects.count()}, '
            f'бронирований: {Reservation.objects.count()}, '
            f'отзывов: {Review.objects.count()}.'
        ))
        self.stdout.write(self.style.WARNING(
            'Доступы: admin / admin12345 (суперпользователь), '
            'manager_anna / pass12345 (сотрудник), '
            'budi / pass12345 (клиент).'
        ))

    def _user(self, username, first_name, last_name, **extra):
        is_superuser = extra.pop('is_superuser', False)
        is_staff = extra.pop('is_staff', False)
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'first_name': first_name,
                'last_name': last_name,
                'email': f'{username}@example.com',
                'is_superuser': is_superuser,
                'is_staff': is_staff,
                **extra,
            },
        )
        if created:
            password = 'admin12345' if is_superuser else 'pass12345'
            user.set_password(password)
            user.save()
        return user
