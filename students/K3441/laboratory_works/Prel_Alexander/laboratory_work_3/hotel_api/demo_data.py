from datetime import timedelta
from django.utils import timezone
from .models import (
    Floor,
    RoomType,
    Room,
    Client,
    Stay,
    Employee,
    CleaningSchedule,
    hotel_transaction,
)
from .reports import midnight


def seed_hotel():
    """Искусственные записи. Повторный setup не удаляет пользовательские данные."""
    today = timezone.localdate()
    origin = today - timedelta(days=90)
    with hotel_transaction():
        floors = [Floor.objects.get_or_create(number=n)[0] for n in [1, 2]]
        types = [
            RoomType.objects.get_or_create(
                capacity=n, defaults={"title": title, "daily_rate": price}
            )[0]
            for n, title, price in [
                (1, "Одноместный", "3000.00"),
                (2, "Двухместный", "2200.00"),
                (3, "Трёхместный", "1800.00"),
            ]
        ]
        rooms = []
        for floor in floors:
            for i, room_type in enumerate(types, 1):
                room, _ = Room.objects.get_or_create(
                    number="{}0{}".format(floor.number, i),
                    defaults={
                        "phone": "+7-000-000-{}0{}".format(floor.number, i),
                        "floor": floor,
                        "room_type": room_type,
                    },
                )
                rooms.append(room)
        clients = []
        for i, (last, first, city) in enumerate(
            [
                ("Примеров", "Олег", "Москва"),
                ("Учебная", "Анна", "Казань"),
                ("Макетов", "Иван", "Москва"),
                ("Демонстрационная", "Мария", "Тула"),
                ("Образцов", "Павел", "Казань"),
            ],
            1,
        ):
            client, created = Client.objects.get_or_create(
                passport_number="DEMO-LR3-{:03}".format(i),
                defaults={
                    "last_name": last,
                    "first_name": first,
                    "city": city,
                    "home_address": "Учебная улица, дом {}".format(i),
                },
            )
            clients.append(client)
            # Заселения создаются только вместе с новым демо-клиентом.
            if created:
                if i <= 3:
                    Stay.objects.create(
                        client=client,
                        room=rooms[0 if i == 1 else 4],
                        check_in=midnight(today - timedelta(days=4 - i)) + timedelta(hours=14),
                    )
                else:
                    Stay.objects.create(
                        client=client,
                        room=rooms[i - 2],
                        check_in=midnight(today - timedelta(days=35 - i)) + timedelta(hours=14),
                        check_out=midnight(today - timedelta(days=32 - i)) + timedelta(hours=12),
                    )
        for i, last in enumerate(["Чистова", "Порядков"]):
            employee, created = Employee.objects.get_or_create(
                last_name=last, first_name="Демо", defaults={"hired_on": origin}
            )
            if created:
                for weekday in range(7):
                    CleaningSchedule.objects.create(
                        employee=employee,
                        floor=floors[(i + weekday) % 2],
                        weekday=weekday,
                        effective_from=origin,
                    )
    return {"rooms": len(rooms), "clients": len(clients)}
