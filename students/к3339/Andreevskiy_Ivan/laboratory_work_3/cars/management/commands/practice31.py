import json
from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from cars.models import Car, CarOwner, DrivingLicense
from cars.queries import practice_queries


class Command(BaseCommand):
    help = "Практика 3.1: создание объектов и все десять запросов ORM"

    @transaction.atomic
    def handle(self, *args, **options):
        specs = [
            ("Toyota", "Camry", "красный"),
            ("Toyota", "Corolla", "белый"),
            ("BMW", "X3", "чёрный"),
            ("Lada", "Vesta", "красный"),
            ("Kia", "Rio", "синий"),
            ("Hyundai", "Solaris", "серый"),
        ]
        cars = []
        for i, (brand, model, color) in enumerate(specs):
            car, _ = Car.objects.update_or_create(
                plate=f"DEMO{i + 1:03}", defaults={"brand": brand, "model": model, "color": color}
            )
            cars.append(car)
        names = ["Олег", "Анна", "Иван", "Мария", "Пётр", "Елена", "Алексей"]
        created = []
        for i, name in enumerate(names):
            owner, _ = CarOwner.objects.get_or_create(
                first_name=name, last_name=f"Учебный{i + 1}", birth_date=date(1980 + i, 1, 15)
            )
            DrivingLicense.objects.update_or_create(
                owner=owner,
                defaults={"number": f"DEMO{i + 1:06}", "issued_on": date(2000 + i, 5, 1), "category": "B"},
            )
            count = 1 + i % 3
            # through_defaults заполняет ассоциативную сущность при .add().
            # У разных владельцев интервалы не пересекаются: свой год на каждого.
            owner.cars.add(
                *(cars[(i + j) % 6] for j in range(count)),
                through_defaults={"started_on": date(2010 + i, 1, 1), "ended_on": date(2011 + i, 1, 1)},
            )
            created.append(
                {
                    "id": owner.id,
                    "name": str(owner),
                    "license": owner.license.number,
                    "cars": list(owner.cars.values_list("plate", flat=True)),
                }
            )
        self.stdout.write("Задание 1: 7 владельцев, 6 машин, удостоверения и владение")
        self.stdout.write(json.dumps(created, ensure_ascii=False, indent=2))
        for label, result in practice_queries().items():
            self.stdout.write("\n" + label)
            self.stdout.write(json.dumps(result, ensure_ascii=False, indent=2, default=str))
