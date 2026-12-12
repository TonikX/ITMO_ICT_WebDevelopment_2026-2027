from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.dateparse import parse_datetime

from climbing.models import Ascent, AscentParticipant, Climber, Club, Mountain


class Command(BaseCommand):
    help = "Добавить демонстрационные клубы, альпинистов, горы и восхождения."

    @transaction.atomic
    def handle(self, *args, **options):
        club, _ = Club.objects.get_or_create(name="Высота", defaults={
            "country": "Россия", "city": "Санкт-Петербург", "contact_person": "Олег Иванов",
            "email": "club@example.com", "phone": "+7 900 000-00-01",
        })
        other_club, _ = Club.objects.get_or_create(name="Вершина", defaults={
            "country": "Россия", "city": "Москва", "contact_person": "Анна Петрова",
            "email": "summit@example.com", "phone": "+7 900 000-00-02",
        })
        climbers = []
        for name, address, member_club in [
            ("Олег Иванов", "Санкт-Петербург, ул. Лесная, д. 1", club),
            ("Анна Петрова", "Москва, ул. Садовая, д. 2", other_club),
            ("Иван Сидоров", "Казань, ул. Центральная, д. 3", None),
        ]:
            climber, _ = Climber.objects.get_or_create(
                full_name=name, address=address, defaults={"club": member_club},
            )
            climbers.append(climber)

        elbrus, _ = Mountain.objects.get_or_create(name="Эльбрус", defaults={
            "elevation_m": 5642, "country": "Россия", "region": "Кавказ",
        })
        kazbek, _ = Mountain.objects.get_or_create(name="Казбек", defaults={
            "elevation_m": 5033, "country": "Грузия", "region": "Кавказ",
        })
        Mountain.objects.get_or_create(name="Белуха", defaults={
            "elevation_m": 4506, "country": "Россия", "region": "Алтай",
        })

        first, _ = Ascent.objects.get_or_create(
            mountain=elbrus, route_description="С юга через Приют одиннадцати",
            planned_start_at=parse_datetime("2026-07-01T06:00:00+03:00"),
            defaults={
                "planned_end_at": parse_datetime("2026-07-03T18:00:00+03:00"),
                "actual_start_at": parse_datetime("2026-07-01T07:00:00+03:00"),
                "actual_end_at": parse_datetime("2026-07-03T16:00:00+03:00"),
                "group_success": True, "group_notes": "Группа вернулась без происшествий.",
            },
        )
        second, _ = Ascent.objects.get_or_create(
            mountain=elbrus, route_description="Северный маршрут",
            planned_start_at=parse_datetime("2026-07-10T06:00:00+03:00"),
            defaults={
                "planned_end_at": parse_datetime("2026-07-12T18:00:00+03:00"),
                "actual_start_at": parse_datetime("2026-07-10T06:00:00+03:00"),
                "actual_end_at": parse_datetime("2026-07-11T12:00:00+03:00"),
                "group_success": False, "group_notes": "Группа вернулась из-за травмы участника.",
            },
        )
        planned, _ = Ascent.objects.get_or_create(
            mountain=kazbek, route_description="Через метеостанцию",
            planned_start_at=parse_datetime("2027-07-01T06:00:00+03:00"),
            defaults={"planned_end_at": parse_datetime("2027-07-03T18:00:00+03:00")},
        )
        for climber in climbers[:2]:
            AscentParticipant.objects.get_or_create(
                ascent=first, climber=climber, defaults={"is_successful": True},
            )
        AscentParticipant.objects.get_or_create(
            ascent=second, climber=climbers[0], defaults={"is_successful": False},
        )
        AscentParticipant.objects.get_or_create(ascent=second, climber=climbers[2], defaults={
            "is_successful": False, "incident_type": "травма",
            "incident_details": "Растяжение голеностопа на спуске. Оказана первая помощь.",
        })
        AscentParticipant.objects.get_or_create(ascent=planned, climber=climbers[1])
        self.stdout.write(self.style.SUCCESS("Демонстрационные данные добавлены. Пользователи не создавались."))
