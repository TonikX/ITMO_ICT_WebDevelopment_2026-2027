"""Практическая работа 3.1: запросы Django ORM (создание, фильтрация, агрегация, аннотация).

Запуск из папки simple_django_web_project:
    python practice_3_1.py
"""
import os
import sys
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_project_murashov.settings")
os.environ.setdefault("DJANGO_SECRET_KEY", "practice-3-1-dev-key")

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402
from django.db.models import Count, Max, Min  # noqa: E402

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership  # noqa: E402


def task_1_create_objects():
    """Задание 1: создать 6–7 автовладельцев, 5–6 автомобилей, удостоверения и 1–3 владения."""
    print("=== ЗАДАНИЕ 1: СОЗДАНИЕ ОБЪЕКТОВ ===")
    Ownership.objects.all().delete()
    DriverLicense.objects.all().delete()
    Car.objects.all().delete()
    CarOwner.objects.filter(is_superuser=False).delete()

    owners_data = [
        ("oleg_ivanov", "Олег", "Иванов", date(1988, 3, 14), "4010 111111", "СПб, Невский пр., 10", "РФ"),
        ("oleg_smirnov", "Олег", "Смирнов", date(1992, 7, 21), "4012 222222", "СПб, ул. Марата, 5", "РФ"),
        ("anna_petrova", "Анна", "Петрова", date(1995, 11, 2), "4015 333333", "Москва, ул. Тверская, 8", "РФ"),
        ("dmitry_volkov", "Дмитрий", "Волков", date(1983, 1, 19), "4008 444444", "Казань, ул. Баумана, 12", "РФ"),
        ("elena_sokolova", "Елена", "Соколова", date(1990, 5, 30), "4011 555555", "СПб, Московский пр., 45", "РФ"),
        ("sergey_morozov", "Сергей", "Морозов", date(1985, 9, 9), "4009 666666", "Москва, ул. Арбат, 17", "РФ"),
    ]
    owners = []
    for username, first, last, birth, passport, addr, nat in owners_data:
        owner = CarOwner(
            username=username,
            first_name=first,
            last_name=last,
            birth_date=birth,
            passport_number=passport,
            home_address=addr,
            nationality=nat,
        )
        owner.set_password("practice123")
        owner.save()
        owners.append(owner)

    cars_data = [
        ("А101АА78", "Toyota", "Camry", "Красный"),
        ("В202ВВ78", "Toyota", "Corolla", "Белый"),
        ("Е303ЕЕ77", "BMW", "X5", "Чёрный"),
        ("К404КК78", "Kia", "Rio", "Красный"),
        ("М505ММ16", "Audi", "A4", "Синий"),
        ("Н606НН77", "Toyota", "RAV4", "Серый"),
    ]
    cars = [
        Car.objects.create(state_number=num, brand=brand, model=model, color=color)
        for num, brand, model, color in cars_data
    ]

    licenses_data = [
        (owners[0], "7801001", "B", date(2008, 6, 15)),
        (owners[1], "7801002", "B", date(2012, 4, 10)),
        (owners[2], "7702003", "B", date(2016, 9, 1)),
        (owners[3], "1603004", "BC", date(2005, 3, 20)),
        (owners[4], "7801005", "B", date(2011, 11, 12)),
        (owners[5], "7702006", "B", date(2009, 8, 5)),
    ]
    for owner, num, ltype, issued in licenses_data:
        DriverLicense.objects.create(owner=owner, license_number=num, type=ltype, issue_date=issued)

    ownerships_data = [
        (owners[0], cars[0], date(2010, 5, 1), date(2015, 5, 1)),
        (owners[0], cars[2], date(2015, 6, 1), None),
        (owners[1], cars[1], date(2013, 3, 10), None),
        (owners[2], cars[3], date(2018, 1, 15), None),
        (owners[2], cars[0], date(2019, 4, 20), None),
        (owners[3], cars[4], date(2010, 8, 12), date(2020, 8, 12)),
        (owners[3], cars[5], date(2021, 2, 1), None),
        (owners[3], cars[2], date(2011, 7, 1), date(2014, 12, 31)),
        (owners[4], cars[1], date(2017, 10, 5), None),
        (owners[5], cars[5], date(2014, 9, 18), date(2020, 12, 1)),
        (owners[5], cars[3], date(2021, 5, 10), None),
    ]
    for owner, car, start, end in ownerships_data:
        Ownership.objects.create(owner=owner, car=car, start_date=start, end_date=end)

    print(f"Создано владельцев: {CarOwner.objects.filter(is_superuser=False).count()}")
    print(f"Создано автомобилей: {Car.objects.count()}")
    print(f"Создано удостоверений: {DriverLicense.objects.count()}")
    print(f"Создано записей о владении: {Ownership.objects.count()}")
    print("Владельцы:", list(CarOwner.objects.filter(is_superuser=False).values_list("last_name", "first_name")))
    print("Автомобили:", [str(c) for c in Car.objects.all()])
    return owners


def task_2_filters(owners):
    """Задание 2: запросы на фильтрацию с использованием related_name и m2m."""
    print("\n=== ЗАДАНИЕ 2: ФИЛЬТРАЦИЯ ===")

    toyota_cars = Car.objects.filter(brand="Toyota")
    print("1) Все машины марки Toyota:", list(toyota_cars))

    olegs = CarOwner.objects.filter(first_name="Олег")
    print("2) Водители с именем Олег:", list(olegs))

    sample_owner = owners[0]
    owner_id = sample_owner.id
    license_obj = DriverLicense.objects.get(owner_id=owner_id)
    print(f"3) Удостоверение владельца id={owner_id} ({sample_owner}):", license_obj)

    red_car_owners = CarOwner.objects.filter(cars__color="Красный").distinct()
    print("4) Владельцы красных машин:", list(red_car_owners))

    owners_from_2010 = CarOwner.objects.filter(ownerships__start_date__year=2010).distinct()
    print("5) Владельцы с началом владения в 2010 году:", list(owners_from_2010))


def task_3_aggregations():
    """Задание 3: агрегация, аннотация, группировка и сортировка с distinct()."""
    print("\n=== ЗАДАНИЕ 3: АГРЕГАЦИЯ И АННОТАЦИЯ ===")

    oldest_license = DriverLicense.objects.aggregate(oldest_issue_date=Min("issue_date"))
    print("1) Дата выдачи самого старшего удостоверения:", oldest_license)

    latest_camry_ownership = Ownership.objects.filter(car__model="Camry").aggregate(
        latest_start_date=Max("start_date")
    )
    print("2) Самая поздняя дата начала владения моделью Camry:", latest_camry_ownership)

    cars_per_owner = (
        CarOwner.objects.filter(is_superuser=False)
        .annotate(cars_count=Count("cars", distinct=True))
        .values_list("last_name", "first_name", "cars_count")
    )
    print("3) Количество машин для каждого водителя:", list(cars_per_owner))

    cars_per_brand = Car.objects.values("brand").annotate(total=Count("id")).order_by("-total", "brand")
    print("4) Количество машин каждой марки:", list(cars_per_brand))

    sorted_owners = (
        CarOwner.objects.filter(licenses__isnull=False)
        .order_by("licenses__issue_date")
        .distinct()
    )
    print(
        "5) Автовладельцы, отсортированные по дате выдачи удостоверения:",
        [(str(o), o.licenses.first().issue_date.isoformat()) for o in sorted_owners],
    )


if __name__ == "__main__":
    call_command("migrate", verbosity=0)
    created_owners = task_1_create_objects()
    task_2_filters(created_owners)
    task_3_aggregations()
