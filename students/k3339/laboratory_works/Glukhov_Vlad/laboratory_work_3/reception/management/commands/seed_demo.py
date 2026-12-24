from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from practice.models import Profession, Skill, Warrior, WarriorSkill
from reception.models import CleaningShift, Employee, Floor, Guest, Room, Stay


class Command(BaseCommand):
    help = "Добавляет пример гостиницы и данные практики 3.2."

    @transaction.atomic
    def handle(self, *args, **options):
        floors_by_number = {
            number: Floor.objects.get_or_create(number=number)[0] for number in (1, 2, 3)
        }
        rooms = []
        for number, floor, kind, rate in (
            ("101", 1, 1, 3200), ("102", 1, 2, 4300), ("103", 1, 3, 5700),
            ("201", 2, 1, 3200), ("202", 2, 2, 4300), ("301", 3, 3, 5700),
        ):
            room, _ = Room.objects.get_or_create(
                number=number,
                defaults={"floor": floors_by_number[floor], "kind": kind, "daily_rate": rate, "phone": f"7{number}"},
            )
            rooms.append(room)
        for i, (first_name, last_name, city) in enumerate(
            [("Анна", "Белова", "Казань"), ("Илья", "Ким", "Псков"), ("Елена", "Смирнова", "Казань")],
        ):
            guest, _ = Guest.objects.get_or_create(
                passport_number=f"ДЕМО-000{i + 1}",
                defaults={"first_name": first_name, "last_name": last_name, "city": city},
            )
            today = timezone.localdate()
            check_in = today - timedelta(days=i + 4)
            check_out = None if i == 0 else today - timedelta(days=i)
            Stay.objects.get_or_create(
                room=rooms[i], guest=guest,
                defaults={"check_in": check_in, "check_out": check_out, "daily_rate": rooms[i].daily_rate},
            )
        for number, floor, kind, rate in (
            ("104", 1, 2, 4300), ("203", 2, 3, 5700), ("204", 2, 2, 4300),
            ("302", 3, 1, 3200), ("303", 3, 2, 4300), ("304", 3, 2, 4300),
        ):
            Room.objects.get_or_create(
                number=number, defaults={"floor": floors_by_number[floor], "kind": kind,
                                        "daily_rate": rate, "phone": f"7{number}"},
            )
        for number, name, surname, city, days in (
            ("104", "Алиса", "Волкова", "Москва", 0), ("201", "Лев", "Морозов", "Тула", 2),
            ("203", "Алёна", "Зорина", "Омск", 1), ("302", "Марк", "Кузнецов", "Сочи", 5),
            ("303", "Вера", "Новикова", "Казань", 0), ("304", "Павел", "Лебедев", "Тверь", 3),
        ):
            guest, _ = Guest.objects.get_or_create(
                passport_number=f"ДЕМО-{number}", defaults={"first_name": name, "last_name": surname, "city": city},
            )
            room = Room.objects.get(number=number)
            if not room.stays.exists() and not guest.stays.exists():
                Stay.objects.create(room=room, guest=guest, daily_rate=room.daily_rate,
                                    check_in=today - timedelta(days=days))
        for last_name, first_name, floors in (
            ("Иванова", "Ольга", (1, 2, 1, 2, 1, 2, 3)),
            ("Орлова", "Светлана", (2, 1, 2, 1, 3, 1, 2)),
            ("Соколова", "Марина", (3, 3, 3, 3, 2, 3, 1)),
        ):
            employee, _ = Employee.objects.get_or_create(last_name=last_name, first_name=first_name)
            for weekday, floor in enumerate(floors, 1):
                CleaningShift.objects.get_or_create(
                    employee=employee, weekday=weekday, defaults={"floor": floors_by_number[floor]},
                )

        profession, _ = Profession.objects.get_or_create(title="Разработчик", defaults={"description": "Пишет программное обеспечение"})
        for name, race, title in (("Алекс", "s", "Python"), ("Мария", "d", "SQL")):
            skill, _ = Skill.objects.get_or_create(title=title)
            warrior, _ = Warrior.objects.get_or_create(name=name, defaults={"race": race, "level": 5, "profession": profession})
            WarriorSkill.objects.get_or_create(warrior=warrior, skill=skill, defaults={"level": 3})
        self.stdout.write(self.style.SUCCESS("Демонстрационные данные готовы."))
