from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from hotels.models import Amenity, Hotel, Reservation, Review, Room, RoomType


DEMO_PASSWORD = "DemoPass2026!"

HOTELS = (
    (
        "Невский Гранд",
        "Санкт-Петербург, Невский проспект, 100",
        "Современный отель в центре Санкт-Петербурга рядом с главными достопримечательностями города.",
        "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Северная Звезда",
        "Санкт-Петербург, набережная реки Фонтанки, 42",
        "Уютный городской отель с тихим внутренним двориком и видом на исторический центр.",
        "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Москва Плаза",
        "Москва, Тверская улица, 18",
        "Деловой отель в пешей доступности от Красной площади, ресторанов и театров.",
        "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Арбат Резиденс",
        "Москва, улица Арбат, 31",
        "Камерный отель для спокойного отдыха в одном из самых известных районов Москвы.",
        "https://images.unsplash.com/photo-1564501049412-61c2a3083791?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Казанский Кремль",
        "Казань, улица Баумана, 15",
        "Семейный отель с национальной кухней и удобным расположением рядом с Кремлём.",
        "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Волжская Жемчужина",
        "Казань, Кремлёвская набережная, 7",
        "Отель с панорамным видом на Волгу, просторными номерами и зоной отдыха.",
        "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Сочи Бриз",
        "Сочи, Курортный проспект, 72",
        "Курортный отель недалеко от моря с бассейном и номерами для семейного отдыха.",
        "https://images.unsplash.com/photo-1455587734955-081b22074882?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Черноморский Берег",
        "Сочи, Приморская улица, 21",
        "Светлый отель у набережной с завтраками, террасой и трансфером до аэропорта.",
        "https://images.unsplash.com/photo-1568084680786-a84f91d1153c?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Балтийский Дом",
        "Калининград, Ленинский проспект, 26",
        "Отель в европейском стиле рядом с музеями, островом Канта и Рыбной деревней.",
        "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Уральский Комфорт",
        "Екатеринбург, улица Малышева, 51",
        "Практичный отель для деловых поездок с рабочими зонами и круглосуточной стойкой.",
        "https://images.unsplash.com/photo-1445019980597-93fa8acb246c?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Сибирь Парк",
        "Новосибирск, Красный проспект, 39",
        "Современный отель с фитнес-залом, конференц-зоной и рестораном сибирской кухни.",
        "https://images.unsplash.com/photo-1495365200479-c4ed1d35e1aa?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Байкал Палас",
        "Иркутск, бульвар Гагарина, 12",
        "Комфортная отправная точка для путешествий к Байкалу с экскурсионным сервисом.",
        "https://images.unsplash.com/photo-1566665797739-1674de7a421a?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Золотое Кольцо",
        "Ярославль, Волжская набережная, 9",
        "Отель в историческом здании с видом на Волгу и атмосферой старого города.",
        "https://images.unsplash.com/photo-1549294413-26f195200c16?auto=format&fit=crop&w=1200&q=80",
    ),
    (
        "Белые Ночи",
        "Петрозаводск, проспект Ленина, 28",
        "Небольшой северный отель для отдыха и путешествий по Карелии.",
        "https://images.unsplash.com/photo-1559599238-308793637427?auto=format&fit=crop&w=1200&q=80",
    ),
)

AMENITIES = (
    "Wi-Fi",
    "Завтрак",
    "Кондиционер",
    "Парковка",
    "Бассейн",
    "Фитнес-зал",
    "Рабочее место",
    "Вид на город",
)

ROOM_TYPES = (
    ("Стандарт", "Уютный номер с одной двуспальной кроватью.", 1, Decimal("3500.00")),
    ("Комфорт", "Просторный номер для пары или небольшой семьи.", 2, Decimal("5200.00")),
    ("Семейный", "Большой номер с отдельной зоной отдыха.", 4, Decimal("7600.00")),
)

GUESTS = (
    ("demo_alexey", "Алексей", "Смирнов", "alexey.demo@example.com"),
    ("demo_maria", "Мария", "Соколова", "maria.demo@example.com"),
    ("demo_ivan", "Иван", "Кузнецов", "ivan.demo@example.com"),
    ("demo_elena", "Елена", "Попова", "elena.demo@example.com"),
    ("demo_dmitry", "Дмитрий", "Волков", "dmitry.demo@example.com"),
    ("demo_anna", "Анна", "Морозова", "anna.demo@example.com"),
)

REVIEW_TEXTS = (
    "Отличное расположение, чистый номер и внимательный персонал. С удовольствием вернусь снова.",
    "Номер полностью соответствовал описанию. Особенно понравились завтрак и тишина ночью.",
    "Удобное бронирование, быстрое заселение и прекрасный вид из окна.",
    "Хороший вариант для поездки на несколько дней. В номере было всё необходимое.",
    "Приятная атмосфера и вежливые сотрудники. Отдельный плюс за удобную кровать.",
)


class Command(BaseCommand):
    help = "Создаёт демонстрационные данные для показа возможностей проекта."

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        today = timezone.localdate()

        owners = []
        for index in range(1, 4):
            owner, _ = User.objects.update_or_create(
                username=f"demo_owner{index}",
                defaults={
                    "first_name": ("Олег", "Наталья", "Сергей")[index - 1],
                    "last_name": ("Орлов", "Белова", "Фёдоров")[index - 1],
                    "email": f"owner{index}.demo@example.com",
                    "phone_number": f"+7999000000{index}",
                },
            )
            owner.set_password(DEMO_PASSWORD)
            owner.save(update_fields=("password",))
            owners.append(owner)

        guests = []
        for index, (username, first_name, last_name, email) in enumerate(GUESTS, 1):
            guest, _ = User.objects.update_or_create(
                username=username,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": email,
                    "phone_number": f"+7999111000{index}",
                },
            )
            guest.set_password(DEMO_PASSWORD)
            guest.save(update_fields=("password",))
            guests.append(guest)

        amenities = {
            name: Amenity.objects.get_or_create(name=name)[0]
            for name in AMENITIES
        }

        hotels = []
        for hotel_index, (name, address, description, image_url) in enumerate(HOTELS):
            hotel, _ = Hotel.objects.update_or_create(
                name=name,
                defaults={
                    "owner": owners[hotel_index % len(owners)],
                    "address": address,
                    "description": description,
                    "image_url": image_url,
                },
            )
            hotels.append(hotel)

            for type_index, (type_name, type_description, capacity, base_price) in enumerate(ROOM_TYPES):
                room_type, _ = RoomType.objects.update_or_create(
                    hotel=hotel,
                    name=type_name,
                    defaults={
                        "description": type_description,
                        "capacity": capacity,
                        "price_per_night": base_price + Decimal(hotel_index * 180),
                    },
                )
                amenity_names = ["Wi-Fi", "Рабочее место"]
                if type_index >= 1:
                    amenity_names += ["Завтрак", "Кондиционер"]
                if type_index == 2:
                    amenity_names += ["Парковка", "Вид на город"]
                if hotel_index % 3 == 0:
                    amenity_names.append("Фитнес-зал")
                if hotel_index % 4 == 0:
                    amenity_names.append("Бассейн")
                room_type.amenities.set(amenities[item] for item in amenity_names)

                for room_index in range(1, 4):
                    number = f"{type_index + 1}{room_index:02d}"
                    Room.objects.update_or_create(
                        hotel=hotel,
                        number=number,
                        defaults={
                            "room_type": room_type,
                            "is_active": not (hotel_index == 13 and room_index == 3),
                        },
                    )

        secondary_statuses = (
            Reservation.Status.PENDING,
            Reservation.Status.CONFIRMED,
            Reservation.Status.CHECKED_IN,
            Reservation.Status.CANCELLED,
        )

        for hotel_index, hotel in enumerate(hotels):
            rooms = list(hotel.rooms.select_related("room_type").order_by("number"))
            guest = guests[hotel_index % len(guests)]

            completed_start = today - timedelta(days=12 + hotel_index)
            completed_end = completed_start + timedelta(days=3)
            completed, _ = Reservation.objects.update_or_create(
                guest=guest,
                room=rooms[hotel_index % 3],
                check_in_date=completed_start,
                check_out_date=completed_end,
                defaults={
                    "guests_count": 1,
                    "status": Reservation.Status.COMPLETED,
                    "actual_check_in_at": timezone.now() - timedelta(days=12 + hotel_index),
                    "actual_check_out_at": timezone.now() - timedelta(days=9 + hotel_index),
                },
            )
            Review.objects.update_or_create(
                reservation=completed,
                defaults={
                    "author": guest,
                    "room": completed.room,
                    "stay_start": completed.check_in_date,
                    "stay_end": completed.check_out_date,
                    "text": REVIEW_TEXTS[hotel_index % len(REVIEW_TEXTS)],
                    "rating": 7 + hotel_index % 4,
                },
            )

            status = secondary_statuses[hotel_index % len(secondary_statuses)]
            second_guest = guests[(hotel_index + 2) % len(guests)]
            if status == Reservation.Status.CHECKED_IN:
                check_in = today - timedelta(days=2)
                check_out = today + timedelta(days=3)
            else:
                check_in = today + timedelta(days=7 + hotel_index)
                check_out = check_in + timedelta(days=2 + hotel_index % 3)

            Reservation.objects.update_or_create(
                guest=second_guest,
                room=rooms[3 + hotel_index % 3],
                check_in_date=check_in,
                check_out_date=check_out,
                defaults={
                    "guests_count": min(2, rooms[3 + hotel_index % 3].room_type.capacity),
                    "status": status,
                    "actual_check_in_at": timezone.now() - timedelta(days=2)
                    if status == Reservation.Status.CHECKED_IN
                    else None,
                    "actual_check_out_at": None,
                },
            )

        self.stdout.write(self.style.SUCCESS("Демонстрационные данные созданы."))
        self.stdout.write(
            "Пользователи demo_alexey … demo_anna, пароль: " + DEMO_PASSWORD
        )
        self.stdout.write(
            f"Итого: {Hotel.objects.count()} отелей, "
            f"{RoomType.objects.count()} типов номеров, "
            f"{Room.objects.count()} номеров, "
            f"{Reservation.objects.count()} бронирований, "
            f"{Review.objects.count()} отзывов."
        )
