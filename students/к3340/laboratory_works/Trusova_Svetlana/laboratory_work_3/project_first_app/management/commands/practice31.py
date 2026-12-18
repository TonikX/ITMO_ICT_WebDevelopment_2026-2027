from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count, Max, Min

from project_first_app.models import Car, CarOwner, DrivingLicense, Ownership

CARS = [
    ("Toyota", "Corolla", "красный"), ("Ford", "Focus", "синий"),
    ("Toyota", "Camry", "белый"), ("Kia", "Rio", "красный"),
    ("Ford", "Fiesta", "серый"), ("Toyota", "Corolla", "чёрный"),
]
PEOPLE = ["Олег Миронов", "Ирина Соколова", "Олег Волков",
          "Анна Котова", "Пётр Серов", "Вера Орлова"]


class Command(BaseCommand):
    help = "Практика 3.1. Демонстрационные записи и выборки"

    @transaction.atomic
    def handle(self, **options):
        out = self.stdout.write
        cars = []
        for i, (brand, model, color) in enumerate(CARS):
            car, _ = Car.objects.get_or_create(
                license_plate=f"А10{i}АА78", brand=brand, model=model, color=color)
            cars.append(car)
            out(str(car))
        for i, name in enumerate(PEOPLE):
            first, last = name.split()
            owner, new = CarOwner.objects.get_or_create(
                username=f"demo31_{i}", first_name=first, last_name=last)
            if new:
                owner.set_unusable_password()
                owner.save()
            license_obj, _ = DrivingLicense.objects.get_or_create(
                owner=owner, number=f"780000010{i}", category="B",
                issued_on=date(2009 - i, 5, 1))
            # Первые два автомобиля сменили владельцев до 2010 года.
            records = [(i, 2010 + i, None)]
            if i == 3:
                records += [(0, 2007, 2009), (1, 2008, 2010)]
            for index, start, end in records:
                row, _ = Ownership.objects.get_or_create(
                    owner=owner, car=cars[index], started_on=date(start, 1, 1),
                    ended_on=date(end, 1, 1) if end else None)
                row.full_clean()
            out(f"{owner} | {license_obj} | " + ", ".join(map(str, owner.cars.all())))

        owners = CarOwner.objects.all()
        out("Toyota: " + ", ".join(map(str, Car.objects.filter(brand="Toyota"))))
        out("Олег: " + ", ".join(map(str, owners.filter(first_name="Олег"))))
        pk = owners.filter(driving_licenses__isnull=False).order_by("?").first().pk
        card = DrivingLicense.objects.filter(owner_id=pk).latest("issued_on")
        out(f"Удостоверение владельца {pk}: {card}")
        red = owners.filter(cars__color="красный").distinct()
        out("Красные машины: " + ", ".join(map(str, red)))
        since = owners.filter(ownerships__started_on__year=2010).distinct()
        out("С 2010 года: " + ", ".join(map(str, since)))

        out(str(DrivingLicense.objects.aggregate(oldest=Min("issued_on"))))
        periods = Ownership.objects.filter(car__model="Corolla")
        out(str(periods.aggregate(last_start=Max("started_on"), last_end=Max("ended_on"))))
        for owner in owners.annotate(total=Count("cars", distinct=True)):
            out(f"{owner}: {owner.total}")
        for item in Car.objects.values("brand").annotate(total=Count("id")).order_by("brand"):
            out(str(item))
        ordered = owners.annotate(issued=Min("driving_licenses__issued_on"))
        for owner in ordered.order_by("issued", "pk").distinct():
            out(f"{owner.issued} | {owner}")
