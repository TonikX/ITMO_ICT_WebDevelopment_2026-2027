from datetime import datetime, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from mountaineering.models import Ascent, Climber, Club, Mountain, Participation


class Command(BaseCommand):
    help = "Добавляет вымышленные данные варианта 15 для демонстрации."

    @transaction.atomic
    def handle(self, *args, **options):
        club, _ = Club.objects.get_or_create(
            name="Северный склон",
            defaults={
                "country": "Россия", "city": "Санкт-Петербург", "contact_name": "Алексей Берегов",
                "email": "north@example.test", "phone": "+7 000 000-00-01",
            },
        )
        other_club, _ = Club.objects.get_or_create(
            name="Вертикаль",
            defaults={
                "country": "Россия", "city": "Казань", "contact_name": "Анна Речная",
                "email": "vertical@example.test", "phone": "+7 000 000-00-02",
            },
        )
        climbers = [
            Climber.objects.get_or_create(
                full_name=name, club=member_club, defaults={"address": address},
            )[0]
            for name, member_club, address in [
                ("Алексей Берегов", club, "Санкт-Петербург, учебный адрес 1"),
                ("Мария Лесная", club, "Санкт-Петербург, учебный адрес 2"),
                ("Анна Речная", other_club, "Казань, учебный адрес 3"),
            ]
        ]
        elbrus = self.mountain("Эльбрус", 5642, "Кавказ")
        belukha = self.mountain("Белуха", 4506, "Алтай")
        self.mountain("Большой Тхач", 2368, "Западный Кавказ")

        self.ascent(elbrus, club, 6, 12, "Южный маршрут", [
            (climbers[0], True, ""), (climbers[2], False, "Участник вернулся на базу."),
        ])
        self.ascent(elbrus, club, 7, 4, "Южный маршрут, повторный выход", [
            (climbers[0], True, ""), (climbers[1], True, ""),
        ])
        self.ascent(belukha, other_club, 7, 16, "Восточный маршрут", [
            (climbers[1], False, "Группа развернулась из-за погоды."),
            (climbers[2], False, ""),
        ])
        self.stdout.write(self.style.SUCCESS("Данные готовы. Период для отчёта: 2026-06-01 ... 2026-07-31."))

    @staticmethod
    def mountain(name, height, region):
        return Mountain.objects.get_or_create(
            name=name, country="Россия", region=region, defaults={"height_m": height},
        )[0]

    @staticmethod
    def ascent(mountain, club, month, day, route, roster):
        start = timezone.make_aware(datetime(2026, month, day, 6))
        end = start + timedelta(hours=9)
        ascent, created = Ascent.objects.get_or_create(
            mountain=mountain, organizer_club=club, route_description=route, planned_start_at=start,
            defaults={
                "planned_end_at": end, "actual_start_at": start, "actual_end_at": end,
                "group_success": any(reached for _, reached, _ in roster),
                "group_notes": "Учебная запись.",
            },
        )
        if created:
            Participation.objects.bulk_create([
                Participation(ascent=ascent, climber=climber, summit_reached=reached, incident=incident)
                for climber, reached, incident in roster
            ])
