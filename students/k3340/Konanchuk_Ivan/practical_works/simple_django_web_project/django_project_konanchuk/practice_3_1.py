import os
from datetime import date

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_project_konanchuk.settings")
django.setup()

from django.db import transaction
from django.db.models import Count, Max, Min

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership


@transaction.atomic
def seed():
    fleet = [
        ("Toyota", "Camry", "Красный"), ("Ford", "Focus", "Синий"),
        ("Toyota", "Corolla", "Белый"), ("Kia", "Rio", "Красный"),
        ("Honda", "Civic", "Серый"), ("Skoda", "Rapid", "Белый"),
    ]
    cars = []
    for i, (brand, model, color) in enumerate(fleet, 1):
        car, _ = Car.objects.get_or_create(
            state_number=f"П{i:03}ОР78", brand=brand, model=model, color=color,
        )
        cars.append(car)

    people = [
        ("Олег", "Орлов", [0, 1, 3]), ("Ирина", "Белова", [2]),
        ("Иван", "Серов", [1, 4]), ("Анна", "Зотова", [3]),
        ("Лев", "Титов", [4, 5]), ("Вера", "Носова", [0]),
    ]
    for i, (first, last, indices) in enumerate(people):
        owner, _ = CarOwner.objects.get_or_create(
            username=f"practice31_{i}", defaults={"first_name": first, "last_name": last},
        )
        DriverLicense.objects.get_or_create(
            owner=owner, number=f"31000000{i:02}", type="B", issue_date=date(2000+i, 6, 1),
        )
        for index in indices:
            Ownership.objects.get_or_create(owner=owner, car=cars[index], start_date=date(2008+i, 1, 1))


def sorted_owners():
    return CarOwner.objects.annotate(first_issue=Min("licenses__issue_date")).order_by("first_issue", "pk").distinct()


def results():
    owner = CarOwner.objects.order_by("?").first()
    license_record = DriverLicense.objects.filter(owner_id=owner.pk).order_by("issue_date", "pk").first()
    names = lambda owners: ", ".join(owners.order_by("pk").values_list("first_name", flat=True))
    counts = CarOwner.objects.annotate(cars_count=Count("cars", distinct=True)).order_by("pk")
    brands = Car.objects.values("brand").annotate(count=Count("id")).order_by("brand")
    return {
        "Toyota": ", ".join(map(str, Car.objects.filter(brand="Toyota").order_by("pk"))),
        "Водители с именем Олег": ", ".join(map(str, CarOwner.objects.filter(first_name="Олег"))),
        f"Удостоверение владельца {owner.pk}": license_record.number if license_record else "нет",
        "Владельцы красных машин": names(CarOwner.objects.filter(cars__color="Красный").distinct()),
        "Начало владения с 2010": names(CarOwner.objects.filter(ownerships__start_date__year__gte=2010).distinct()),
        "Первое удостоверение": DriverLicense.objects.aggregate(value=Min("issue_date"))["value"],
        "Последнее начало владения Camry": Ownership.objects.filter(car__model="Camry").aggregate(value=Max("start_date"))["value"],
        "Машин у владельцев": ", ".join(f"{o.first_name} {o.cars_count}" for o in counts),
        "Машин по маркам": ", ".join(f"{row['brand']} {row['count']}" for row in brands),
        "По дате удостоверения": ", ".join(o.first_name for o in sorted_owners()),
    }


if __name__ == "__main__":
    seed()
    print(f"В базе владельцев: {CarOwner.objects.count()}, автомобилей: {Car.objects.count()}, "
          f"удостоверений: {DriverLicense.objects.count()}, связей владения: {Ownership.objects.count()}")
    for label, result in results().items():
        print(f"{label}: {result}")
