import os
import random
import sys
from datetime import datetime
from pathlib import Path


PRACTICE_PROJECT = (
    Path(__file__).resolve().parents[1]
    / "simple_django_web_project"
    / "django_project_suslikova"
)
sys.path.insert(0, str(PRACTICE_PROJECT))
os.environ["DJANGO_SETTINGS_MODULE"] = "django_project_suslikova.settings"

import django

django.setup()

from django.contrib.auth import get_user_model
from django.db.models import Count, Max, Min
from django.utils import timezone

from project_first_app.models import Car, DriverLicense, Ownership


OWNER_DATA = (
    {
        "username": "practice31_oleg_sidorov",
        "first_name": "Олег",
        "last_name": "Сидоров",
        "email": "oleg.sidorov@example.test",
        "passport_number": "P310000001",
        "home_address": "Санкт-Петербург",
        "nationality": "Россия",
    },
    {
        "username": "practice31_maria_ivanova",
        "first_name": "Мария",
        "last_name": "Иванова",
        "email": "maria.ivanova@example.test",
        "passport_number": "P310000002",
        "home_address": "Москва",
        "nationality": "Россия",
    },
    {
        "username": "practice31_pavel_smirnov",
        "first_name": "Павел",
        "last_name": "Смирнов",
        "email": "pavel.smirnov@example.test",
        "passport_number": "P310000003",
        "home_address": "Казань",
        "nationality": "Россия",
    },
    {
        "username": "practice31_oleg_kuznetsov",
        "first_name": "Олег",
        "last_name": "Кузнецов",
        "email": "oleg.kuznetsov@example.test",
        "passport_number": "P310000004",
        "home_address": "Новосибирск",
        "nationality": "Россия",
    },
    {
        "username": "practice31_elena_volkova",
        "first_name": "Елена",
        "last_name": "Волкова",
        "email": "elena.volkova@example.test",
        "passport_number": "P310000005",
        "home_address": "Екатеринбург",
        "nationality": "Россия",
    },
    {
        "username": "practice31_igor_orlov",
        "first_name": "Игорь",
        "last_name": "Орлов",
        "email": "igor.orlov@example.test",
        "passport_number": "P310000006",
        "home_address": "Пермь",
        "nationality": "Россия",
    },
)

CAR_DATA = (
    ("P31-001", "Toyota", "Camry", "Красный"),
    ("P31-002", "Toyota", "Corolla", "Белый"),
    ("P31-003", "Honda", "Civic", "Красный"),
    ("P31-004", "Kia", "Rio", "Синий"),
    ("P31-005", "Skoda", "Octavia", "Серый"),
    ("P31-006", "Lada", "Vesta", "Красный"),
)

OWNERSHIP_DATA = (
    (0, 0, 2010),
    (0, 1, 2013),
    (1, 2, 2010),
    (1, 3, 2015),
    (2, 3, 2010),
    (3, 4, 2015),
    (4, 5, 2016),
    (5, 1, 2014),
)


def date_time(year, month, day):
    return timezone.make_aware(datetime(year, month, day))


def create_demo_data():
    user_model = get_user_model()
    owners = []
    created_owners = 0
    for owner_data in OWNER_DATA:
        owner, created = user_model.objects.get_or_create(
            username=owner_data["username"],
            defaults={
                key: value
                for key, value in owner_data.items()
                if key != "username"
            },
        )
        if created:
            owner.set_unusable_password()
            owner.save(update_fields=("password",))
            created_owners += 1
        owners.append(owner)

    cars = []
    created_cars = 0
    for registration_number, make, model, color in CAR_DATA:
        car, created = Car.objects.get_or_create(
            registration_number=registration_number,
            defaults={"make": make, "model": model, "color": color},
        )
        cars.append(car)
        created_cars += int(created)

    created_licenses = 0
    for index, owner in enumerate(owners, start=1):
        _, created = DriverLicense.objects.get_or_create(
            owner=owner,
            defaults={
                "license_number": f"D{index:08d}",
                "license_type": "B",
                "issue_date": date_time(2005 + index, 1, 15),
            },
        )
        created_licenses += int(created)

    created_ownerships = 0
    for owner_index, car_index, start_year in OWNERSHIP_DATA:
        _, created = Ownership.objects.get_or_create(
            owner=owners[owner_index],
            car=cars[car_index],
            defaults={
                "start_date": date_time(start_year, 1, 1),
                "end_date": None,
            },
        )
        created_ownerships += int(created)

    print(
        "Создано новых объектов: "
        f"владельцев — {created_owners}, "
        f"автомобилей — {created_cars}, "
        f"удостоверений — {created_licenses}, "
        f"владений — {created_ownerships}."
    )
    return owners, cars


def display_created_objects(owners, cars):
    print("\nСозданные владельцы и их удостоверения:")
    for owner in owners:
        license_record = owner.driver_licenses.get()
        print(
            f"  id={owner.pk}: {owner.get_full_name()} — "
            f"удостоверение {license_record.license_number} "
            f"(категория {license_record.license_type})"
        )

    print("\nСозданные автомобили и владельцы:")
    for car in cars:
        owner_names = ", ".join(
            car.ownerships.select_related("owner")
            .order_by("owner__last_name", "owner__first_name")
            .values_list("owner__first_name", flat=True)
        )
        print(
            f"  id={car.pk}: {car.make} {car.model}, "
            f"{car.color}, № {car.registration_number}; "
            f"владельцы: {owner_names}"
        )


def display_filter_queries(owners):
    user_model = get_user_model()

    print("\n1. Все автомобили марки Toyota:")
    for car in Car.objects.filter(make__iexact="Toyota").order_by(
        "registration_number"
    ):
        print(f"  {car.registration_number}: {car}")

    print("\n2. Владельцы с именем Олег:")
    for owner in user_model.objects.filter(first_name__iexact="Олег").order_by(
        "last_name"
    ):
        print(f"  id={owner.pk}: {owner.get_full_name()}")

    random_owner = random.choice(owners)
    random_owner_id = random_owner.id
    license_record = DriverLicense.objects.get(owner_id=random_owner_id)
    print(
        "\n3. Удостоверение случайного владельца: "
        f"id владельца={random_owner_id}, {license_record.license_number}"
    )

    print("\n4. Владельцы красных автомобилей:")
    red_owners = user_model.objects.filter(
        ownerships__car__color__iexact="Красный"
    ).distinct().order_by("last_name", "first_name")
    for owner in red_owners:
        print(f"  id={owner.pk}: {owner.get_full_name()}")

    print("\n5. Владельцы, начавшие владение в 2010 году:")
    owners_from_2010 = user_model.objects.filter(
        ownerships__start_date__year=2010
    ).distinct().order_by("last_name", "first_name")
    for owner in owners_from_2010:
        print(f"  id={owner.pk}: {owner.get_full_name()}")


def display_aggregation_queries():
    print("\n6. Дата выдачи самого старого водительского удостоверения:")
    oldest_license_date = DriverLicense.objects.aggregate(
        oldest_issue_date=Min("issue_date")
    )["oldest_issue_date"]
    if oldest_license_date:
        print(f"  {oldest_license_date:%d.%m.%Y}")
    else:
        print("  Удостоверений пока нет.")

    model_with_closed_ownership = (
        Car.objects.filter(ownerships__end_date__isnull=False)
        .order_by("model")
        .values_list("model", flat=True)
        .distinct()
        .first()
    )
    print("\n7. Самая поздняя дата окончания владения для существующей модели:")
    if model_with_closed_ownership:
        latest_end_date = Ownership.objects.filter(
            car__model=model_with_closed_ownership,
            end_date__isnull=False,
        ).aggregate(latest_end_date=Max("end_date"))["latest_end_date"]
        print(
            f"  Модель {model_with_closed_ownership}: "
            f"{latest_end_date:%d.%m.%Y}"
        )
    else:
        print("  В базе пока нет завершённых периодов владения.")

    user_model = get_user_model()
    print("\n8. Количество автомобилей у каждого водителя:")
    drivers = (
        user_model.objects.filter(ownerships__isnull=False)
        .annotate(car_count=Count("ownerships__car", distinct=True))
        .distinct()
        .order_by("last_name", "first_name")
    )
    for driver in drivers:
        print(f"  {driver.get_full_name()}: {driver.car_count}")

    print("\n9. Количество автомобилей каждой марки:")
    cars_per_make = (
        Car.objects.values("make")
        .annotate(car_count=Count("pk"))
        .order_by("make")
    )
    for row in cars_per_make:
        print(f"  {row['make']}: {row['car_count']}")

    print("\n10. Владельцы, отсортированные по дате выдачи удостоверения:")
    owners_by_license_date = (
        user_model.objects.filter(driver_licenses__isnull=False)
        .annotate(license_issue_date=Min("driver_licenses__issue_date"))
        .distinct()
        .order_by("license_issue_date", "last_name", "first_name")
    )
    for owner in owners_by_license_date:
        print(
            f"  {owner.get_full_name()}: "
            f"{owner.license_issue_date:%d.%m.%Y}"
        )


if __name__ == "__main__":
    demo_owners, demo_cars = create_demo_data()
    display_created_objects(demo_owners, demo_cars)
    display_filter_queries(demo_owners)
    display_aggregation_queries()
