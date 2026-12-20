import json
from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count, Max, Min, Q

from project_first_app.models import Car, DriverLicense, Owner, Ownership


car_data = [
    ("Toyota", "Yaris", "красный"),
    ("Toyota", "Corolla", "серебристый"),
    ("Honda", "Civic", "красный"),
    ("Kia", "Rio", "белый"),
    ("Skoda", "Fabia", "синий"),
    ("Honda", "Jazz", "зелёный"),
]
owner_names = ["Олег", "Ада", "Мира", "Илья", "Олег", "Ева", "Марк"]
ownership_plan = [[1, 2], [3], [4, 6], [5, 1, 3], [2], [1, 4], [6]]


def seed_objects():
    cars = {
        number: Car.objects.get_or_create(
            registration_number=f"ORM-CAR-{number}",
            defaults={"make": make, "model": model, "color": color},
        )[0]
        for number, (make, model, color) in enumerate(car_data, start=1)
    }
    owner_ids = []
    for number, first_name in enumerate(owner_names, start=1):
        owner, _ = Owner.objects.get_or_create(
            username=f"orm-owner-{number}",
            defaults={
                "first_name": first_name,
                "last_name": f"Пример {number}",
                "passport_number": f"DEMO-P31-{number}",
                "home_address": f"Учебный адрес {number}",
                "nationality": "Учебный пример",
                "is_active": False,
                "password": "!",
            },
        )
        DriverLicense.objects.get_or_create(
            number=f"ORM-DL-{number}",
            defaults={"owner": owner, "license_type": "B", "issued_on": date(2009 + number, 1, 15)},
        )
        owner_ids.append(owner.pk)
        for car_number in ownership_plan[number - 1]:
            period = Ownership(
                owner=owner,
                car=cars[car_number],
                start_date=date(2009 + number, 2, 1),
                end_date=date(2009 + number, 11, 30),
            )
            if not Ownership.objects.filter(
                car=period.car, owner=owner, start_date=period.start_date, end_date=period.end_date
            ).exists():
                period.full_clean()
                period.save()
    return Owner.objects.filter(pk__in=owner_ids), Car.objects.filter(pk__in=[c.pk for c in cars.values()])


def report(owners, cars):
    licenses = DriverLicense.objects.filter(owner__in=owners)
    license_owner_id = owners.order_by("username").values_list("id", flat=True).first()
    license_example = licenses.get(owner_id=license_owner_id, number="ORM-DL-1")
    return {
        "created_owners": list(owners.order_by("username").values_list("username", flat=True)),
        "created_cars": list(cars.order_by("registration_number").values_list("registration_number", flat=True)),
        "toyota_cars": list(cars.filter(make="Toyota").values_list("model", flat=True).order_by("model")),
        "oleg_drivers": list(owners.filter(first_name="Олег").values_list("username", flat=True).order_by("username")),
        "sample_license": {"owner_id": license_owner_id, "number": license_example.number},
        "red_car_owners": list(
            owners.filter(cars__in=cars.filter(color="красный"))
            .values_list("username", flat=True).order_by("username").distinct()
        ),
        "owners_since_2010": list(
            owners.filter(ownerships__start_date__year=2010, ownerships__car__in=cars)
            .values_list("username", flat=True).order_by("username").distinct()
        ),
        "earliest_license": licenses.aggregate(result=Min("issued_on"))["result"],
        "latest_yaris_ownership_end": Ownership.objects.filter(
            owner__in=owners, car__in=cars.filter(model="Yaris")
        ).aggregate(result=Max("end_date"))["result"],
        "cars_per_driver": list(
            owners.annotate(total=Count("cars", filter=Q(cars__in=cars), distinct=True))
            .order_by("username").values_list("username", "total")
        ),
        "cars_by_make": list(cars.values("make").annotate(total=Count("pk")).order_by("make")),
        "owners_by_license_issued": list(
            owners.annotate(earliest_license=Min("licenses__issued_on"))
            .order_by("earliest_license", "username")
            .values_list("username", "earliest_license").distinct()
        ),
    }


class Command(BaseCommand):
    help = "Создаёт синтетические записи и выполняет запросы практики 3.1."

    @transaction.atomic
    def handle(self, *args, **options):
        owners, cars = seed_objects()
        self.stdout.write(json.dumps(report(owners, cars), ensure_ascii=False, default=str, indent=2))
