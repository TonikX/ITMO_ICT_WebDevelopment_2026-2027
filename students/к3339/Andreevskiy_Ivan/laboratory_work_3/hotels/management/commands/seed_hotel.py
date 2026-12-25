from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from hotels.models import CleaningSchedule, Employee, Floor, Guest, Room, RoomType, Stay, StayGuest
from hotels.transactions import hotel_transaction


class Command(BaseCommand):
    help = "Демонстрационные данные гостиницы, без сброса существующей БД"

    @hotel_transaction
    def handle(self, *args, **options):
        today = timezone.localdate()
        year = today.year
        types = []
        for name, capacity, price in [("single", 1, "2000"), ("double", 2, "3500"), ("triple", 3, "5000")]:
            types.append(
                RoomType.objects.get_or_create(
                    name=name, defaults={"capacity": capacity, "daily_price": price}
                )[0]
            )
        floors = [Floor.objects.get_or_create(number=i)[0] for i in [1, 2]]
        rooms = []
        for i, number in enumerate(["101", "102", "103", "201", "202", "203"]):
            rooms.append(
                Room.objects.get_or_create(
                    number=number,
                    defaults={
                        "floor": floors[i // 3],
                        "room_type": types[i % 3],
                        "phone": f"+7-812-000-{number}",
                    },
                )[0]
            )
        guests = []
        for i, (last, first) in enumerate(
            [("Иванов", "Иван"), ("Петрова", "Анна"), ("Сидоров", "Олег"), ("Смирнова", "Мария")]
        ):
            guests.append(
                Guest.objects.get_or_create(
                    passport_number=f"DEMO{i + 1:06}", defaults={"last_name": last, "first_name": first}
                )[0]
            )
        specs = [
            (rooms[0], date(year, 1, 1), date(year, 1, 4), [(guests[0], "Москва")]),
            (rooms[1], date(year, 1, 2), date(year, 1, 5), [(guests[1], "Казань"), (guests[2], "Москва")]),
            (rooms[3], today - timedelta(days=2), None, [(guests[3], "Тула")]),
        ]
        for room, start, end, people in specs:
            stay, created = Stay.objects.get_or_create(
                room=room,
                check_in=start,
                defaults={"check_out": end, "daily_rate": room.room_type.daily_price},
            )
            if created:
                for guest, city in people:
                    StayGuest.objects.create(stay=stay, guest=guest, origin_city=city)
        employee, _ = Employee.objects.get_or_create(
            last_name="Васильева", first_name="Елена", hired_on=date(year - 1, 1, 1)
        )
        for weekday in range(1, 8):
            CleaningSchedule.objects.get_or_create(
                employee=employee,
                weekday=weekday,
                valid_from=date(year, 1, 1),
                defaults={"floor": floors[weekday % 2]},
            )
        self.stdout.write(
            self.style.SUCCESS("Готовы 2 этажа, 6 номеров, 4 клиента, 3 заселения и расписание уборки.")
        )
