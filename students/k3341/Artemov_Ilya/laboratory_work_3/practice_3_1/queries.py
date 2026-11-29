from datetime import date

from django.contrib.auth.hashers import make_password
from django.db import transaction
from django.db.models import Count, Max, Min

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership


CARS = (
    ("М301ММ178", "Toyota", "Camry", "красный"),
    ("М302ММ178", "Toyota", "Corolla", "белый"),
    ("М303ММ178", "Lada", "Vesta", "красный"),
    ("М304ММ178", "Kia", "Rio", "синий"),
    ("М305ММ178", "Kia", "Ceed", "серый"),
    ("М306ММ178", "Hyundai", "Solaris", "чёрный"),
)

# Номер автомобиля в CARS, первый и последний годы владения.
OWNERS = (
    ("Олег", "Смирнов", 2008, [(0, 2010, 2013), (1, 2015, 2019), (2, 2020, None)]),
    ("Анна", "Волкова", 2011, [(0, 2014, 2017), (3, 2018, 2020)]),
    ("Олег", "Орлов", 2015, [(2, 2016, 2019)]),
    ("Ирина", "Белова", 2018, [(4, 2019, 2021), (5, 2023, None)]),
    ("Павел", "Кузнецов", 2017, [(0, 2018, 2022), (1, 2020, None)]),
    ("Дарья", "Соколова", 2009, [(3, 2010, 2017)]),
    ("Максим", "Лебедев", 2020, [(4, 2022, None), (0, 2023, None), (3, 2021, None)]),
)


@transaction.atomic
def create_objects():
    cars = []
    for number, brand, model_name, color in CARS:
        car, _ = Car.objects.select_for_update().get_or_create(
            registration_number=number,
            defaults={"brand": brand, "model_name": model_name, "color": color},
        )
        cars.append(car)

    owners = []
    for index, (first_name, last_name, issue_year, periods) in enumerate(OWNERS, start=1):
        owner, _ = CarOwner.objects.get_or_create(
            username=f"practice31_owner{index}",
            defaults={
                "first_name": first_name,
                "last_name": last_name,
                "password": make_password(None),
                "is_active": False,
            },
        )
        owners.append(owner)
        DriverLicense.objects.get_or_create(
            number=f"310000{index:04d}",
            defaults={"owner": owner, "category": "B", "issue_date": date(issue_year, 5, 1)},
        )
        for car_index, start_year, end_year in periods:
            ownership = Ownership(
                owner=owner,
                car=cars[car_index],
                start_date=date(start_year, 1, 1),
                end_date=date(end_year, 12, 31) if end_year is not None else None,
            )
            if not Ownership.objects.filter(
                owner=owner, car=ownership.car, start_date=ownership.start_date
            ).exists():
                ownership.full_clean()
                ownership.save()
    return owners, cars


def display_created(owners, cars):
    print("Задание 1. Созданные объекты")
    for car in cars:
        print(f"  {car}, {car.color}")
    for owner in owners:
        license_ = owner.driver_licenses.get()
        periods = [
            f"{row.car} ({row.start_date} — {row.end_date or 'по настоящее время'})"
            for row in owner.ownerships.select_related("car")
        ]
        print(f"  {owner}, удостоверение {license_}: {', '.join(periods)}")


def show_filters(owners, cars):
    print("\nЗадание 2. Фильтрация")
    print("  Toyota:", list(cars.filter(brand="Toyota")))
    print("  Водители с именем Олег:", list(owners.filter(first_name="Олег")))
    owner_id = owners.order_by("?").values_list("id", flat=True).first()
    license_ = DriverLicense.objects.get(owner_id=owner_id)
    print(f"  Удостоверение случайного владельца с id={owner_id}:", license_)
    print("  Владельцы красных машин:", list(owners.filter(cars__color="красный").distinct()))
    print("  Начало владения в 2010:", list(owners.filter(ownerships__start_date__year=2010).distinct()))


def show_aggregates(owners, cars):
    print("\nЗадание 3. Агрегация и сортировка")
    print("  Дата выдачи самого старого удостоверения:", DriverLicense.objects.filter(
        owner__in=owners,
    ).aggregate(oldest=Min("issue_date"))["oldest"])
    print("  Последняя дата начала владения Camry:", Ownership.objects.filter(
        car__in=cars, car__model_name="Camry",
    ).aggregate(latest=Max("start_date"))["latest"])
    for owner in owners.annotate(car_count=Count("cars", distinct=True)):
        print(f"  {owner}: {owner.car_count} авт.")
    for row in cars.values("brand").annotate(car_count=Count("id")).order_by("brand"):
        print(f"  {row['brand']}: {row['car_count']} авт.")
    ordered_owners = owners.annotate(first_issue=Min("driver_licenses__issue_date"))
    ordered_owners = ordered_owners.order_by("first_issue", "pk").distinct()
    print("  Владельцы по дате выдачи удостоверения:", list(ordered_owners))


def main():
    owners, cars = create_objects()
    display_created(owners, cars)
    demo_owners = CarOwner.objects.filter(pk__in=[owner.pk for owner in owners])
    demo_cars = Car.objects.filter(pk__in=[car.pk for car in cars])
    show_filters(demo_owners, demo_cars)
    show_aggregates(demo_owners, demo_cars)


main()
