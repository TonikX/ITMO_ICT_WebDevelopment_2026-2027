from django.core.management.base import BaseCommand
from django.db import transaction

from rooms.models import Building, Feature, Room


class Command(BaseCommand):
    help = "Создаёт синтетический каталог аудиторий без учётных записей."

    @transaction.atomic
    def handle(self, *args, **options):
        north, _ = Building.objects.get_or_create(name="Северный", defaults={"address": "Учебная улица, 1"})
        south, _ = Building.objects.get_or_create(name="Южный", defaults={"address": "Учебная улица, 2"})
        equipment = {}
        for name in ("Проектор", "Маркерная доска", "Компьютеры", "Круглый стол"):
            equipment[name], _ = Feature.objects.get_or_create(name=name)
        entries = [
            (north, "104", "Семинарская", 20, ["Проектор", "Маркерная доска"]),
            (north, "217", "Компьютерный класс", 24, ["Компьютеры", "Проектор"]),
            (north, "305", "Переговорная", 10, ["Круглый стол"]),
            (north, "412", "Малая лекционная", 44, ["Проектор", "Маркерная доска"]),
            (south, "106", "Групповая комната", 14, ["Круглый стол", "Маркерная доска"]),
            (south, "203", "Открытая лаборатория", 16, ["Компьютеры"]),
            (south, "310", "Большая лекционная", 72, ["Проектор"]),
            (south, "401", "Комната для консультаций", 8, ["Маркерная доска"]),
        ]
        for building, code, name, capacity, features in entries:
            room, created = Room.objects.get_or_create(
                building=building, code=code, defaults={"name": name, "capacity": capacity}
            )
            if created:
                room.features.set(equipment[feature] for feature in features)
        self.stdout.write(self.style.SUCCESS(f"Учебный каталог: {len(entries)} аудиторий."))
