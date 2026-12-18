from datetime import date

from django.db import transaction
from project_first_app.models import Car, CarOwner, DriverLicense, Ownership

OWNERS = (
    ("Олег", "Соколов"),
    ("Анна", "Волкова"),
    ("Илья", "Орлов"),
    ("Мария", "Смирнова"),
    ("Олег", "Кузнецов"),
    ("Вера", "Попова"),
    ("Павел", "Лебедев"),
)
CARS = (
    ("Toyota", "Corolla", "красный"),
    ("Toyota", "Camry", "красный"),
    ("Kia", "Rio", "белый"),
    ("Kia", "Ceed", "синий"),
    ("Ford", "Focus", "серый"),
    ("Lada", "Vesta", "чёрный"),
)
# Owner and car numbers are one-based. End dates are inclusive.
OWNERSHIPS = (
    (1, 1, 2010, 2011),
    (1, 2, 2010, 2012),
    (2, 1, 2012, 2015),
    (3, 3, 2014, None),
    (4, 4, 2017, None),
    (5, 5, 2018, None),
    (6, 6, 2020, None),
    (7, 1, 2021, None),
)


@transaction.atomic
def seed():
    owners = {}
    cars = {}
    for number, (first_name, last_name) in enumerate(OWNERS, 1):
        owner, _ = CarOwner.objects.get_or_create(
            username=f"practice31-{number}",
            defaults={
                "first_name": first_name,
                "last_name": last_name,
                "password": "!",
            },
        )
        owners[number] = owner
        DriverLicense.objects.get_or_create(
            number=f"310000{number:04d}",
            defaults={
                "owner": owner,
                "category": DriverLicense.Category.B,
                "issued_on": date(2004 + number, 6, 1),
            },
        )

    for number, (brand, model, color) in enumerate(CARS, 1):
        cars[number], _ = Car.objects.get_or_create(
            registration_number=f"PR31-{number}",
            defaults={"brand": brand, "model_name": model, "color": color},
        )

    for owner_number, car_number, start, end in OWNERSHIPS:
        Ownership.objects.get_or_create(
            owner=owners[owner_number],
            car=cars[car_number],
            start_date=date(start, 1, 1),
            defaults={"end_date": date(end, 12, 31) if end else None},
        )

    return owners, cars


def show(label, value):
    print(f"{label}: {value}")


def create_objects():
    owners, cars = seed()
    owner_rows = CarOwner.objects.filter(pk__in=[owner.pk for owner in owners.values()])
    car_rows = Car.objects.filter(pk__in=[car.pk for car in cars.values()])
    licenses = DriverLicense.objects.filter(owner__in=owner_rows)
    ownerships = Ownership.objects.filter(owner__in=owner_rows, car__in=car_rows)

    show(
        "A. Владельцы",
        list(owner_rows.values_list("username", "first_name", "last_name")),
    )
    show("A. Автомобили", list(cars.values()))
    show("A. Удостоверения", list(licenses))
    show(
        "A. Записи владения",
        list(
            ownerships.values_list(
                "owner__username", "car__registration_number", "start_date", "end_date"
            )
        ),
    )
    return owners, owner_rows, car_rows, licenses, ownerships
