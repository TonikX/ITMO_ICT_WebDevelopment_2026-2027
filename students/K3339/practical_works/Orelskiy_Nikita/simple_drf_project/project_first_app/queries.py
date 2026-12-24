from datetime import datetime
from typing import Any

from django.db import transaction
from django.db.models import Count, Max, Min
from django.utils.timezone import make_aware

from .models import Car, CarOwner, DrivingLicense, Ownership


def january(year: int) -> datetime:
    return make_aware(datetime(year, 1, 1))


@transaction.atomic
def fill_owners() -> None:
    people = [
        ("Олег", "Соколов", 2007),
        ("Анна", "Морозова", 2009),
        ("Егор", "Лебедев", 2010),
        ("Олег", "Смирнов", 2011),
        ("Ирина", "Орлова", 2013),
        ("Илья", "Волков", 2015),
    ]
    vehicles = [
        ("Toyota", "Camry", "красный"),
        ("Toyota", "Corolla", "белый"),
        ("Lada", "Vesta", "красный"),
        ("Kia", "Rio", "синий"),
        ("Kia", "Ceed", "серый"),
        ("Toyota", "Camry", "черный"),
    ]
    owners = []
    cars = []
    for i, (name, surname, year) in enumerate(people, 1):
        owner, created = CarOwner.objects.get_or_create(
            username=f"driver{i}", defaults={"first_name": name, "last_name": surname}
        )
        if created:
            owner.set_unusable_password()
            owner.save(update_fields=["password"])
        owners.append(owner)
        DrivingLicense.objects.get_or_create(
            owner=owner,
            number=f"310000000{i}",
            defaults={"license_type": "B", "issued_at": january(year)},
        )
    for i, (brand, model, color) in enumerate(vehicles, 1):
        car, _ = Car.objects.get_or_create(
            registration_number=f"А10{i}ВС78",
            defaults={"brand": brand, "model_name": model, "color": color},
        )
        cars.append(car)
    periods = [
        (1, 1, 2010, 2015),
        (2, 1, 2015, 2022),
        (3, 1, 2022, None),
        (2, 2, 2010, None),
        (4, 3, 2018, None),
        (5, 4, 2016, None),
        (6, 5, 2019, None),
        (1, 6, 2016, 2024),
        (5, 6, 2024, None),
    ]
    for driver, number, start, end in periods:
        Ownership.objects.get_or_create(
            owner=owners[driver - 1],
            car=cars[number - 1],
            start_date=january(start),
            end_date=january(end) if end else None,
        )


def answers() -> dict[str, Any]:
    owners = CarOwner.objects.all()
    chosen = owners.get(username="driver2")
    camry = Ownership.objects.filter(car__model_name="Camry")
    return {
        "Марка Toyota": Car.objects.filter(brand="Toyota"),
        "Имя Олег": owners.filter(first_name="Олег"),
        f"Удостоверение владельца {chosen.pk}": DrivingLicense.objects.get(
            owner_id=chosen.pk
        ),
        "Владельцы красных машин": owners.filter(cars__color="красный").distinct(),
        "Начало владения в 2010 году": owners.filter(
            ownerships__start_date__year=2010
        ).distinct(),
        "Первое удостоверение": DrivingLicense.objects.aggregate(
            first=Min("issued_at")
        )["first"],
        "Последнее окончание владения Camry": camry.aggregate(last=Max("end_date"))[
            "last"
        ],
        "Последнее начало владения Camry": camry.aggregate(last=Max("start_date"))[
            "last"
        ],
        "Машины по водителям": owners.annotate(
            total=Count("cars", distinct=True)
        ).values_list("last_name", "total"),
        "Машины по маркам": Car.objects.values("brand")
        .annotate(total=Count("pk"))
        .order_by("brand"),
        "Порядок выдачи удостоверений": owners.annotate(
            issued=Min("driving_licenses__issued_at")
        )
        .order_by("issued", "pk")
        .distinct(),
    }
