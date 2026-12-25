import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from hotels.models import User, Amenity, Hotel, RoomType, Room, Reservation, Review


HOTELS = [
    ('Невский берег', 'ООО "Северная столица"', 'Санкт-Петербург', 'Невский пр., 112', 4,
     'Отель в центре города, до Московского вокзала пять минут пешком. Тихие номера во двор.'),
    ('Кронверк', 'Петров А. В.', 'Санкт-Петербург', 'Кронверкский пр., 49', 3,
     'Небольшой отель рядом с Петропавловской крепостью и зоопарком.'),
    ('Балтика', 'ООО "Балт Отель"', 'Калининград', 'ул. Пушкина, 3', 3,
     'Уютная гостиница недалеко от набережной Преголи.'),
    ('Арбат Хаус', 'АО "Москва Отели"', 'Москва', 'ул. Арбат, 20', 5,
     'Пятизвёздочный отель в историческом центре, есть спа и ресторан на крыше.'),
    ('Садовое кольцо', 'ИП Смирнова Е. Н.', 'Москва', 'Садовая-Кудринская ул., 8', 4,
     'Современный бизнес-отель с конференц-залом.'),
    ('Волжский', 'ООО "Волга Тур"', 'Казань', 'ул. Баумана, 51', 4,
     'Отель на пешеходной улице, рядом Кремль.'),
    ('Горный воздух', 'Иванов С. С.', 'Сочи', 'Курортный пр., 75', 4,
     'Отель с бассейном и видом на море, до пляжа 300 метров.'),
    ('Сибирь', 'ООО "Сибирские отели"', 'Новосибирск', 'Красный пр., 18', 3,
     'Недорогой отель в центре Новосибирска.'),
]

AMENITIES = ['Wi-Fi', 'Кондиционер', 'Телевизор', 'Мини-бар', 'Сейф', 'Фен', 'Ванна',
             'Балкон', 'Парковка', 'Бассейн', 'Завтрак', 'Спа', 'Трансфер', 'Ресторан']

ROOM_TYPES = [
    ('Стандарт', 'Одна двуспальная или две односпальные кровати', 1, 2),
    ('Комфорт', 'Номер побольше, с рабочим местом', 1.4, 2),
    ('Семейный', 'Две комнаты, подходит для семьи с детьми', 1.8, 4),
    ('Люкс', 'Просторный номер с гостиной', 3, 3),
]

REVIEW_TEXTS = [
    'Всё понравилось, чисто и тихо.',
    'Хороший номер, но завтрак так себе.',
    'Персонал вежливый, заселили раньше времени. Спасибо!',
    'Слышно соседей, в остальном нормально.',
    'Отличное расположение, рядом всё есть.',
    'Wi-Fi работал плохо, а так неплохо за свои деньги.',
]


class Command(BaseCommand):
    help = 'Заполняет базу тестовыми данными (отели, номера, пользователи, брони)'

    def handle(self, *args, **options):
        random.seed(42)

        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123',
                                          first_name='Анна', last_name='Админова')
        users = []
        names = [('ivan', 'Иван', 'Иванов'), ('petr', 'Пётр', 'Петров'), ('maria', 'Мария', 'Сидорова'),
                 ('oleg', 'Олег', 'Кузнецов'), ('elena', 'Елена', 'Смирнова')]
        for login, first, last in names:
            u, created = User.objects.get_or_create(username=login, defaults={
                'first_name': first, 'last_name': last, 'email': f'{login}@example.com',
                'phone': f'+7999{random.randint(1000000, 9999999)}',
            })
            if created:
                u.set_password('user12345')
                u.save()
            users.append(u)

        amenities = {}
        for name in AMENITIES:
            amenities[name], _ = Amenity.objects.get_or_create(name=name)

        if Hotel.objects.exists():
            self.stdout.write('Отели уже есть, пропускаю')
            return

        for name, owner, city, address, stars, desc in HOTELS:
            hotel = Hotel.objects.create(name=name, owner=owner, city=city, address=address,
                                         stars=stars, description=desc)
            hotel.amenities.set(random.sample([amenities[a] for a in
                                               ['Парковка', 'Бассейн', 'Завтрак', 'Спа', 'Трансфер', 'Ресторан', 'Wi-Fi']], 3))
            base_price = 2500 + stars * 900
            room_num = 100
            for rt_name, rt_desc, k, cap in ROOM_TYPES[:random.randint(2, 4)]:
                rt = RoomType.objects.create(hotel=hotel, name=rt_name, description=rt_desc,
                                             price=round(base_price * k, -2), capacity=cap)
                rt.amenities.set(random.sample([amenities[a] for a in AMENITIES[:8]], 4))
                for i in range(random.randint(2, 4)):
                    room_num += 1
                    Room.objects.create(room_type=rt, number=str(room_num), floor=room_num // 100 + i // 2)

        today = date.today()
        rooms = list(Room.objects.all())
        # брони в прошлом месяце (уже заселены/выселены) и на будущее
        for room in random.sample(rooms, 20):
            u = random.choice(users)
            start = today - timedelta(days=random.randint(3, 40))
            end = start + timedelta(days=random.randint(2, 7))
            status = Reservation.CHECKED_OUT if end < today else Reservation.CHECKED_IN
            r = Reservation.objects.create(user=u, room=room, date_from=start, date_to=end,
                                           guests_count=1, status=status)
            r.checked_in_at = timezone.now() - timedelta(days=(today - start).days)
            if status == Reservation.CHECKED_OUT:
                r.checked_out_at = timezone.now() - timedelta(days=(today - end).days)
            r.save()
            if status == Reservation.CHECKED_OUT and random.random() > 0.3:
                Review.objects.create(room=room, author=u, stay_from=start, stay_to=end,
                                      text=random.choice(REVIEW_TEXTS), rating=random.randint(5, 10))

        for room in random.sample(rooms, 10):
            start = today + timedelta(days=random.randint(5, 30))
            if room.is_free(start, start + timedelta(days=3)):
                Reservation.objects.create(user=random.choice(users), room=room, date_from=start,
                                           date_to=start + timedelta(days=3), guests_count=1)

        self.stdout.write(self.style.SUCCESS('Готово! admin/admin123, пользователи ivan, petr ... пароль user12345'))
