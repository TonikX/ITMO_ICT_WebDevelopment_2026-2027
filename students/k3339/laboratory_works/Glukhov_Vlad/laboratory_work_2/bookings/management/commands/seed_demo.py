from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from bookings.models import Hotel, Room
from project_first_app.models import Car, Owner, Ownership


class Command(BaseCommand):
    help = "Добавляет демонстрационные отели, автомобили и историю владения."

    @transaction.atomic
    def handle(self, *args, **options):
        for name, address, owner, description in (
            ("Ладога", "Санкт-Петербург, набережная реки Карповки, 10", "Север Групп", "Тихий отель на Петроградской стороне."),
            ("Белые ночи", "Санкт-Петербург, Лиговский проспект, 34", "Городские отели", "Отель рядом с Московским вокзалом."),
        ):
            hotel, _ = Hotel.objects.get_or_create(name=name, defaults={"address": address, "owner": owner, "description": description})
            for number in range(101, 106):
                kind = Room.Type.values[(number - 101) % 3]
                Room.objects.get_or_create(
                    hotel=hotel, number=str(number),
                    defaults={"kind": kind, "price": 3200 + (number - 101) * 650, "capacity": 2 + number % 2, "amenities": "Wi-Fi, душ, рабочий стол"},
                )
        owners = [
            Owner.objects.get_or_create(first_name=first, last_name=last, defaults={"birth_date": date(1995, 2, i)})[0]
            for i, (first, last) in enumerate(
                [("Алексей", "Орлов"), ("Анна", "Ким"), ("Иван", "Волков"), ("Мария", "Белова"), ("Ольга", "Романова")], 1,
            )
        ]
        for i, (brand, model) in enumerate(
            [("Lada", "Vesta"), ("Kia", "Rio"), ("Renault", "Logan"), ("Ford", "Focus"),
             ("Toyota", "Camry"), ("Hyundai", "Solaris"), ("Skoda", "Rapid")], 1,
        ):
            car, _ = Car.objects.get_or_create(
                plate=f"Д{i:03d}ЕМО", defaults={"brand": brand, "model": model, "color": "серый"},
            )
            for owner, year in zip(owners[:2], (2020, 2022)):
                if i <= 4:
                    Ownership.objects.get_or_create(
                        owner=owner, car=car, started_on=date(year, 1, 1),
                        defaults={"ended_on": date(year + 2, 1, 1) if year == 2020 else None},
                    )
        self.stdout.write(self.style.SUCCESS("Демонстрационные данные готовы."))
