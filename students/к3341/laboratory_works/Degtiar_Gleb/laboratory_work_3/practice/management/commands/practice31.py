from datetime import date
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count, Min, Max
from practice.models import Car, Owner, License, Ownership


class Command(BaseCommand):
    help = "Демонстрация трёх заданий практики 3.1"

    @transaction.atomic
    def handle(self, *args, **options):
        cars = []
        for i in range(6):
            car, _ = Car.objects.get_or_create(plate=f"DEMO-{i}", defaults={
                "brand": "Toyota" if i < 3 else "Ford", "model": "Corolla" if i < 3 else "Focus",
                "color": "красный" if i % 2 else "белый"})
            cars.append(car)
        for i, name in enumerate(["Олег", "Анна", "Иван", "Алина", "Игорь", "Елена", "Роман"]):
            owner, _ = Owner.objects.get_or_create(name=name)
            License.objects.get_or_create(owner=owner, defaults={"issued": date(2005+i, 1, 10)})
            for j in range(1+i%3):
                Ownership.objects.get_or_create(owner=owner, car=cars[(i+j)%6], defaults={
                    "start": date(2010+i, 2, 1), "end": date(2012+i, 3, 1)})
        owner_id = Owner.objects.order_by("?").values_list("id", flat=True).first()
        license_obj = License.objects.get(owner_id=owner_id)
        self.stdout.write(f"Удостоверение владельца {owner_id}: {license_obj.pk}, {license_obj.issued}")
        queries = {
            "Созданные автомобили": Car.objects.values(),
            "Владельцы и машины": Owner.objects.values("name", "cars__plate", "license__issued"),
            "Toyota": Car.objects.filter(brand="Toyota").values(),
            "Олег": Owner.objects.filter(name="Олег").values(),
            "Владельцы красных машин": Owner.objects.filter(cars__color="красный").values().distinct(),
            "Начало владения в 2010": Owner.objects.filter(ownerships__start__year=2010).values().distinct(),
            "Машин у водителя": Owner.objects.values("id", "name").annotate(total=Count("cars", distinct=True)),
            "Машин по маркам": Car.objects.values("brand").annotate(total=Count("id")),
            "По выдаче удостоверения": Owner.objects.order_by("license__issued").values("name","license__issued"),
        }
        for title, rows in queries.items():
            self.stdout.write(f"{title}: {list(rows)}")
        self.stdout.write(str(License.objects.aggregate(oldest=Min("issued"))))
        self.stdout.write(str(Ownership.objects.filter(car__model="Corolla").aggregate(latest=Max("end"))))
