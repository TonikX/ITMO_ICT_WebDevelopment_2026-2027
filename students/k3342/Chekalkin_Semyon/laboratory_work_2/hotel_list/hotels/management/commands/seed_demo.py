"""
Демо-данные, чтобы было что листать (пагинация) и искать (фильтры).

Запуск из папки hotel_list:
    python manage.py seed_demo

Команду можно запускать повторно: get_or_create не создаёт дубликаты
(отель ищется по названию, тип номера по отелю и названию и т.д.).
Существующие данные не меняются и не удаляются.
"""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from hotels.models import Amenity, AmenityInRoom, Hotel, Room, RoomType

# (название, владелец, адрес, описание)
HOTELS = [
    ('Балтийская волна', 'ООО «Норд-Отель»', 'Санкт-Петербург, Морская наб., 15',
     'Современный отель у Финского залива с видом на море.'),
    ('Невский двор', 'ИП Соколов А. В.', 'Санкт-Петербург, Невский пр., 88',
     'Бутик-отель в историческом здании в самом центре города.'),
    ('Сосновый бор', 'АО «Загородный отдых»', 'Ленинградская обл., Зеленогорск, Приморское ш., 540',
     'Загородный отель в сосновом лесу, рядом пляж и прогулочные тропы.'),
    ('Кремлёвский', 'ООО «Москва Сити Отель»', 'Москва, ул. Тверская, 3',
     'Отель бизнес-класса в пяти минутах от Красной площади.'),
    ('Арбат Хаус', 'ИП Кузнецова Е. П.', 'Москва, ул. Арбат, 24',
     'Уютный небольшой отель на пешеходной улице.'),
    ('Волжский берег', 'ООО «Поволжье Тур»', 'Казань, ул. Баумана, 51',
     'Отель с панорамным видом на Волгу и Казанский кремль.'),
    ('Золотое кольцо', 'АО «Ярославль Отель»', 'Ярославль, Волжская наб., 7',
     'Классический отель в центре старого города.'),
    ('Морской бриз', 'ООО «Черноморье»', 'Сочи, Курортный пр., 103',
     'Курортный отель с собственным пляжем и бассейном.'),
    ('Горный воздух', 'ООО «Красная Поляна Резорт»', 'Сочи, Эсто-Садок, ул. Горная, 12',
     'Горнолыжный отель у подъёмника, зимой и летом.'),
    ('Байкальская жемчужина', 'ИП Иванов Д. С.', 'Листвянка, ул. Горького, 85',
     'Деревянный отель на берегу Байкала.'),
    ('Уральские самоцветы', 'ООО «Урал Отель»', 'Екатеринбург, ул. Малышева, 44',
     'Городской отель рядом с метро и деловым центром.'),
    ('Калининградский янтарь', 'ООО «Янтарный край»', 'Калининград, Ленинский пр., 81',
     'Отель недалеко от острова Канта и Рыбной деревни.'),
]

# (название типа, цена за ночь, вместимость, удобства, сколько номеров)
ROOM_TYPES = [
    ('Стандарт', Decimal('3500'), 2, ['Wi-Fi', 'Кондиционер'], 3),
    ('Семейный', Decimal('6500'), 4, ['Wi-Fi', 'Завтрак', 'Парковка'], 2),
    ('Люкс', Decimal('12000'), 2, ['Wi-Fi', 'Мини-бар', 'Завтрак', 'Бассейн'], 1),
]


class Command(BaseCommand):
    help = 'Добавляет демонстрационные отели, типы номеров, номера и удобства'

    @transaction.atomic   # либо всё создаётся, либо ничего (при ошибке откат)
    def handle(self, *args, **options):
        created = 0
        for i, (name, owner, address, description) in enumerate(HOTELS):
            hotel, is_new = Hotel.objects.get_or_create(
                name=name,
                defaults={'owner': owner, 'address': address, 'description': description},
            )
            created += is_new
            # У разных отелей немного разные цены, чтобы фильтр по цене был нагляднее
            price_factor = Decimal('0.7') + Decimal(i % 5) * Decimal('0.2')

            for type_name, price, capacity, amenity_names, rooms_count in ROOM_TYPES:
                room_type, _ = RoomType.objects.get_or_create(
                    hotel=hotel, name=type_name,
                    defaults={'price': (price * price_factor).quantize(Decimal('1')),
                              'capacity': capacity},
                )
                for amenity_name in amenity_names:
                    amenity, _ = Amenity.objects.get_or_create(name=amenity_name)
                    AmenityInRoom.objects.get_or_create(room_type=room_type, amenity=amenity)
                # номера вида 101, 102 ... (сотня = порядковый номер типа)
                floor = ROOM_TYPES.index((type_name, price, capacity, amenity_names, rooms_count)) + 1
                for n in range(1, rooms_count + 1):
                    Room.objects.get_or_create(room_type=room_type, room_number=f'{floor}{n:02d}')

        self.stdout.write(self.style.SUCCESS(
            f'Готово. Новых отелей: {created}, всего отелей: {Hotel.objects.count()}.'
        ))
