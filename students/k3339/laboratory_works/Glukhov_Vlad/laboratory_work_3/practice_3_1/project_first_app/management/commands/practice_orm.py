from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count, Max, Min

from project_first_app.models import Car, DrivingLicense, Owner, Ownership


class Command(BaseCommand):
    help = "Практика 3.1: создание объектов, фильтрация и агрегация через Django ORM."

    @transaction.atomic
    def handle(self, *args, **options):
        cars = [
            Car.objects.get_or_create(
                plate=f"ОРМ-{i}", defaults={"brand": brand, "model": model, "color": color},
            )[0]
            for i, (brand, model, color) in enumerate(
                [("Toyota", "Corolla", "красный"), ("Toyota", "Yaris", "синий"),
                 ("Kia", "Rio", "красный"), ("Ford", "Focus", "белый"),
                 ("Skoda", "Octavia", "серый"), ("Lada", "Vesta", "красный")], 1,
            )
        ]
        names = ["Олег", "Анна", "Пётр", "Ольга", "Денис", "Нина", "Илья"]
        owners = []
        for i, name in enumerate(names):
            owner, _ = Owner.objects.get_or_create(first_name=name, last_name=f"Тестовый-{i + 1}", defaults={"birth_date": date(1988 + i, 1, 1)})
            owners.append(owner)
            DrivingLicense.objects.get_or_create(owner=owner, defaults={"number": f"DEMO-LIC-{i + 1}", "issued_on": date(2007 + i, 1, 1)})
            year = 2010 + 3 * i
            for offset in range(1 + i % 3):
                Ownership.objects.get_or_create(
                    owner=owner, car=cars[(i + offset) % len(cars)], started_on=date(year, 1, 1),
                    defaults={"ended_on": date(year + 2, 1, 1)},
                )

        entries = Owner.objects.filter(pk__in=[owner.pk for owner in owners])
        vehicles = Car.objects.filter(pk__in=[car.pk for car in cars])
        report = [
            ("Созданные владельцы", entries.values_list("first_name", "last_name")),
            ("Созданные автомобили", vehicles.values_list("brand", "model")),
            ("Toyota", vehicles.filter(brand="Toyota").values_list("model", flat=True)),
            ("Водители по имени Олег", entries.filter(first_name="Олег").values_list("last_name", flat=True)),
            ("Удостоверение владельца", DrivingLicense.objects.get(owner_id=owners[0].pk).number),
            ("Владельцы красных машин", entries.filter(cars__color="красный").distinct().values_list("first_name", flat=True)),
            ("Владение началось в 2010", entries.filter(ownerships__started_on__year=2010).distinct().values_list("first_name", flat=True)),
            ("Самое раннее удостоверение", entries.aggregate(Min("license__issued_on"))),
            ("Самый поздний конец владения Corolla", Ownership.objects.filter(car__model="Corolla").aggregate(Max("ended_on"))),
            ("Машин на водителя", entries.annotate(total=Count("cars", distinct=True)).values_list("first_name", "total")),
            ("Машин каждой марки", vehicles.values("brand").annotate(total=Count("id")).order_by("brand")),
            ("Владельцы по дате выдачи", entries.order_by("license__issued_on").distinct().values_list("first_name", "license__issued_on")),
        ]
        for title, result in report:
            self.stdout.write(f"{title}: {list(result) if hasattr(result, 'query') else result}")
