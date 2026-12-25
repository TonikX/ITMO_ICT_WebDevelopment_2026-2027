import os
import sys
from datetime import date
from pathlib import Path

import django
from django.apps import apps
from django.db import transaction
from django.db.models import Count, Max, Min

if not apps.ready:
    project_dir = Path(__file__).resolve().parents[1] / "simple_django_web_project"
    sys.path.insert(0, str(project_dir))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_project_govorov.settings")
    django.setup()

from project_first_app.models import Car, DrivingLicense, Owner, Ownership

cars_data = [
    ("Toyota", "Camry", "красный"),
    ("Kia", "Rio", "белый"),
    ("Toyota", "Corolla", "серый"),
    ("Lada", "Vesta", "красный"),
    ("Hyundai", "Solaris", "синий"),
    ("Renault", "Logan", "белый"),
]
owners_data = [
    ("Олег", "Морозов", (0, 1)),
    ("Анна", "Соколова", (2,)),
    ("Илья", "Волков", (3,)),
    ("Мария", "Никитина", (4,)),
    ("Денис", "Кузнецов", (5,)),
    ("Олег", "Павлов", (0,)),
]

with transaction.atomic():
    cars = [
        Car.objects.get_or_create(
            plate=f"PR31-{i}", defaults={"brand": brand, "model": model, "color": color}
        )[0]
        for i, (brand, model, color) in enumerate(cars_data, 1)
    ]
    owners = []
    for i, (first_name, last_name, car_indexes) in enumerate(owners_data, 1):
        owner, _ = Owner.objects.get_or_create(
            username=f"practice31_{i}", defaults={"first_name": first_name, "last_name": last_name}
        )
        owners.append(owner)
        DrivingLicense.objects.get_or_create(
            number=f"PR31-{i}",
            defaults={"owner": owner, "license_type": "B", "issued_at": date(2008 + i, 1, 1)},
        )
        for car_index in car_indexes:
            start_date = date(2020 + i, 1, 1)
            Ownership.objects.get_or_create(
                owner=owner,
                car=cars[car_index],
                start_date=start_date,
                defaults={"end_date": date(2021 + i, 1, 1)},
            )

sample_owners = Owner.objects.filter(pk__in=[owner.pk for owner in owners])
sample_cars = Car.objects.filter(pk__in=[car.pk for car in cars])
sample_owners = sample_owners.prefetch_related("cars", "drivinglicense_set")
for owner in sample_owners:
    print(
        owner,
        [str(card) for card in owner.drivinglicense_set.all()],
        [str(car) for car in owner.cars.all()],
    )

print("Toyota:", list(sample_cars.filter(brand="Toyota")))
print("Водители по имени Олег:", list(sample_owners.filter(first_name="Олег")))
print("Удостоверение:", DrivingLicense.objects.get(owner_id=owners[0].pk, number="PR31-1"))
print("Владельцы красных машин:", list(sample_owners.filter(cars__color="красный").distinct()))
print(
    "Начало владения в 2021:",
    list(sample_owners.filter(ownership__start_date__year=2021).distinct()),
)

licenses = DrivingLicense.objects.filter(owner__in=sample_owners, number__startswith="PR31-")
print("Старейшее удостоверение:", licenses.aggregate(oldest=Min("issued_at")))
print(
    "Последнее начало владения Camry:",
    Ownership.objects.filter(
        owner__in=sample_owners, car__in=sample_cars, car__model="Camry"
    ).aggregate(latest=Max("start_date")),
)
print(
    "Машин на водителя:",
    list(
        sample_owners.annotate(car_count=Count("cars", distinct=True)).values_list(
            "username", "car_count"
        )
    ),
)
print(
    "Машин по маркам:",
    list(sample_cars.values("brand").annotate(car_count=Count("pk")).order_by("brand")),
)
print(
    "Водители по дате выдачи:",
    list(
        sample_owners.filter(drivinglicense__number__startswith="PR31-")
        .order_by("drivinglicense__issued_at", "pk")
        .distinct()
    ),
)
