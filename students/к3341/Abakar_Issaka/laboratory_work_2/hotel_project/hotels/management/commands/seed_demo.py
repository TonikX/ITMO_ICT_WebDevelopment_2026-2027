from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from hotels.models import Owner, Hotel, Amenity, RoomType, Room, Reservation, Review


def aware(d, hour):
    """Дата + час -> aware datetime."""
    return timezone.make_aware(datetime.combine(d, time(hour, 0)))


class Command(BaseCommand):
    help = 'Заполняет базу демонстрационными данными'

    def handle(self, *args, **options):
        if Hotel.objects.exists():
            self.stdout.write('Данные уже есть, пропускаю.')
            return

        User = get_user_model()
        today = timezone.localdate()

        # --- пользователи ---
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin12345')
        users = []
        for username, first, last in [
            ('ivan', 'Иван', 'Петров'),
            ('anna', 'Анна', 'Смирнова'),
            ('maria', 'Мария', 'Иванова'),
            ('john', 'Джон', 'Смит'),
        ]:
            users.append(User.objects.create_user(
                username, password='guest12345', first_name=first, last_name=last))

        # --- справочники ---
        amenities = [Amenity.objects.create(name=n) for n in [
            'Wi-Fi', 'Кондиционер', 'Телевизор', 'Мини-бар',
            'Завтрак включён', 'Балкон', 'Фен', 'Сейф']]
        types = {
            'Эконом': (RoomType.objects.create(name='Эконом', description='Простой номер'), 2, Decimal('0.7')),
            'Стандарт': (RoomType.objects.create(name='Стандарт', description='Стандартный номер'), 2, Decimal('1.0')),
            'Семейный': (RoomType.objects.create(name='Семейный', description='Для семьи'), 4, Decimal('1.5')),
            'Люкс': (RoomType.objects.create(name='Люкс', description='Просторный номер'), 3, Decimal('2.2')),
        }
        type_names = list(types)

        # --- владельцы и отели ---
        hotels_data = [
            ('Гранд Отель Невский', 'Сергей Орлов', '+7 911 111-11-11', 'orlov@example.com',
             'Санкт-Петербург', 'Невский проспект, 10', 'Отель в центре города.', 4000),
            ('Морской бриз', 'Елена Волкова', '+7 922 222-22-22', 'volkova@example.com',
             'Сочи', 'ул. Приморская, 5', 'Отель у моря.', 3500),
            ('Уют', 'Павел Соколов', '+7 933 333-33-33', 'sokolov@example.com',
             'Москва', 'ул. Тверская, 21', 'Небольшой уютный отель.', 3000),
        ]
        rooms = []
        for h_idx, (name, owner_name, phone, email, city, address, desc, base) in enumerate(hotels_data):
            owner = Owner.objects.create(full_name=owner_name, phone=phone, email=email)
            hotel = Hotel.objects.create(name=name, owner=owner, city=city,
                                         address=address, description=desc)
            for r in range(5):
                tname = type_names[r % len(type_names)]
                rtype, capacity, mult = types[tname]
                room = Room.objects.create(
                    hotel=hotel, number=str(101 + r), room_type=rtype,
                    price=(Decimal(base) * mult).quantize(Decimal('1')),
                    capacity=capacity,
                    description=f'{tname}, этаж {1 + r // 2}')
                room.amenities.set(amenities[: 3 + (h_idx + r) % 5])
                rooms.append(room)

        # --- бронирования ---
        reservations_done = []
        # выселены за последний месяц
        for k in range(6):
            ci = today - timedelta(days=25 - k * 4)
            co = ci + timedelta(days=3)
            res = Reservation.objects.create(
                user=users[k % 4], room=rooms[(k * 2) % len(rooms)],
                check_in=ci, check_out=co, guests=1,
                status=Reservation.Status.CHECKED_OUT,
                checked_in_at=aware(ci, 14), checked_out_at=aware(co, 12))
            reservations_done.append(res)
        # сейчас проживают
        for k in range(3):
            ci = today - timedelta(days=1)
            Reservation.objects.create(
                user=users[k % 4], room=rooms[1 + k * 2], check_in=ci,
                check_out=today + timedelta(days=2), guests=1,
                status=Reservation.Status.CHECKED_IN,
                checked_in_at=timezone.now() - timedelta(hours=20))
        # будущие брони
        for k in range(4):
            ci = today + timedelta(days=5 + k)
            Reservation.objects.create(
                user=users[(k + 1) % 4], room=rooms[7 + k * 2], check_in=ci,
                check_out=ci + timedelta(days=3), guests=2,
                status=Reservation.Status.BOOKED)
        # старое выселение (больше месяца назад)
        Reservation.objects.create(
            user=users[0], room=rooms[12], check_in=today - timedelta(days=60),
            check_out=today - timedelta(days=57), guests=1,
            status=Reservation.Status.CHECKED_OUT,
            checked_in_at=aware(today - timedelta(days=60), 14),
            checked_out_at=aware(today - timedelta(days=57), 12))

        # --- отзывы ---
        texts = ['Отличный номер, всё чисто.', 'Хороший сервис, вернусь снова.',
                 'Неплохо за свои деньги.', 'Очень понравилось расположение.']
        for res, text, rating in zip(reservations_done, texts, [9, 8, 6, 10]):
            Review.objects.create(author=res.user, room=res.room,
                                  stay_from=res.check_in, stay_to=res.check_out,
                                  text=text, rating=rating)

        self.stdout.write(self.style.SUCCESS('Демо-данные созданы.'))
        self.stdout.write('Админ: admin / admin12345; клиенты: ivan, anna, maria, john / guest12345')