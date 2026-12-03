from datetime import date
import random

from django.core.management.base import BaseCommand
from django.db.models import Count, Max, Min

from owners_app.models import Car, CarOwner, DriverLicense, Ownership


def seed_practice_3_1():
    """Создает 7 автовладельцев, 6 автомобилей, права и связи владения."""
    Ownership.objects.all().delete()
    DriverLicense.objects.all().delete()
    Car.objects.all().delete()
    CarOwner.objects.filter(is_superuser=False).delete()

    owners_spec = [
        ("oleg_smirnov", "Олег", "Смирнов", date(1988, 4, 12), "4010 112233", "ул. Ленина, 10", "РФ", "78AA100001", "B", date(2007, 6, 15)),
        ("oleg_kuznetsov", "Олег", "Кузнецов", date(1992, 9, 21), "4012 445566", "пр. Невский, 54", "РФ", "78AA100002", "B", date(2011, 3, 20)),
        ("ivan_petrov", "Иван", "Петров", date(1985, 1, 5), "4005 778899", "ул. Садовая, 8", "РФ", "78AA100003", "BC", date(2004, 11, 2)),
        ("anna_sokolova", "Анна", "Соколова", date(1996, 7, 19), "4016 223344", "Кронверкский пр., 49", "РФ", "78AA100004", "B", date(2015, 8, 10)),
        ("dmitry_volkov", "Дмитрий", "Волков", date(1990, 12, 3), "4011 556677", "ул. Ломоносова, 9", "РФ", "78AA100005", "B", date(2009, 5, 18)),
        ("elena_morozova", "Елена", "Морозова", date(1999, 2, 27), "4019 889900", "ул. Чайковского, 12", "РФ", "78AA100006", "B", date(2018, 9, 1)),
        ("nikita_tyunyaev", "Никита", "Тюняев", date(2004, 5, 14), "4024 334455", "Вяземский пер., 5", "РФ", "78AA100007", "B", date(2022, 7, 14)),
    ]

    owners = []
    for username, first_name, last_name, birth, passport, addr, nat, lic_num, lic_type, lic_date in owners_spec:
        owner = CarOwner.objects.create_user(
            username=username,
            password="password123",
            first_name=first_name,
            last_name=last_name,
            birth_date=birth,
            passport_number=passport,
            home_address=addr,
            nationality=nat,
        )
        DriverLicense.objects.create(
            owner=owner,
            license_number=lic_num,
            license_type=lic_type,
            issue_date=lic_date,
        )
        owners.append(owner)

    cars_spec = [
        ("A101AA78", "Toyota", "Camry", "Красный"),
        ("B202BB78", "Toyota", "Corolla", "Белый"),
        ("C303CC78", "BMW", "X5", "Чёрный"),
        ("E404EE78", "Kia", "Rio", "Красный"),
        ("K505KK78", "Hyundai", "Solaris", "Синий"),
        ("M606MM78", "Toyota", "RAV4", "Серый"),
    ]
    cars = [
        Car.objects.create(state_number=num, brand=brand, model=model, color=color)
        for num, brand, model, color in cars_spec
    ]

    ownership_links = [
        (owners[0], cars[0], date(2012, 5, 1), None),
        (owners[0], cars[1], date(2008, 3, 10), date(2015, 6, 1)),
        (owners[1], cars[2], date(2016, 4, 20), None),
        (owners[2], cars[0], date(2006, 7, 12), date(2012, 4, 15)),
        (owners[2], cars[3], date(2018, 9, 1), None),
        (owners[3], cars[4], date(2019, 11, 5), None),
        (owners[4], cars[5], date(2014, 2, 18), None),
        (owners[4], cars[3], date(2011, 8, 22), date(2018, 8, 25)),
        (owners[5], cars[1], date(2020, 6, 10), None),
        (owners[6], cars[2], date(2023, 1, 15), None),
        (owners[6], cars[5], date(2024, 3, 20), None),
    ]
    for owner, car, start, end in ownership_links:
        Ownership.objects.create(owner=owner, car=car, start_date=start, end_date=end)

    return owners, cars


def execute_all_queries():
    """Выполняет все запросы ПР 3.1 (задания 2 и 3)."""
    toyota_cars = Car.objects.filter(brand="Toyota")
    oleg_drivers = CarOwner.objects.filter(first_name="Олег")

    random_owner = CarOwner.objects.filter(licenses__isnull=False).order_by("id").first()
    random_owner_id = random_owner.id
    owner_license = DriverLicense.objects.get(owner_id=random_owner_id)

    red_car_owners = CarOwner.objects.filter(cars__color="Красный").distinct()
    owners_since_2010 = CarOwner.objects.filter(ownerships__start_date__year__gte=2010).distinct()

    oldest_license_date = DriverLicense.objects.aggregate(oldest_date=Min("issue_date"))
    latest_camry_ownership = Ownership.objects.filter(car__model="Camry").aggregate(
        latest_date=Max("start_date")
    )
    cars_per_driver = CarOwner.objects.filter(is_superuser=False).annotate(
        car_count=Count("cars", distinct=True)
    )
    cars_per_brand = Car.objects.values("brand").annotate(brand_count=Count("id")).order_by("-brand_count")
    owners_sorted_by_license = (
        CarOwner.objects.filter(licenses__isnull=False)
        .order_by("licenses__issue_date")
        .distinct()
    )

    return {
        "toyota_cars": toyota_cars,
        "oleg_drivers": oleg_drivers,
        "random_owner": random_owner,
        "owner_license": owner_license,
        "red_car_owners": red_car_owners,
        "owners_since_2010": owners_since_2010,
        "oldest_license_date": oldest_license_date,
        "latest_camry_ownership": latest_camry_ownership,
        "cars_per_driver": cars_per_driver,
        "cars_per_brand": cars_per_brand,
        "owners_sorted_by_license": owners_sorted_by_license,
    }


class Command(BaseCommand):
    help = "Заполняет БД данными ПР 3.1 и выполняет все запросы с выводом в консоль"

    def handle(self, *args, **options):
        owners, cars = seed_practice_3_1()
        self.stdout.write(self.style.SUCCESS(f"Создано автовладельцев: {len(owners)}, автомобилей: {len(cars)}"))

        res = execute_all_queries()
        self.stdout.write("\n--- Задание 2. Фильтрация ---")
        self.stdout.write(f"1. Toyota: {list(res['toyota_cars'])}")
        self.stdout.write(f"2. Водители с именем Олег: {list(res['oleg_drivers'])}")
        self.stdout.write(f"3. Удостоверение владельца id={res['random_owner'].id}: {res['owner_license']}")
        self.stdout.write(f"4. Владельцы красных машин: {list(res['red_car_owners'])}")
        self.stdout.write(f"5. Владельцы с датой владения >= 2010: {list(res['owners_since_2010'])}")

        self.stdout.write("\n--- Задание 3. Агрегация и аннотация ---")
        self.stdout.write(f"1. Самое старое ВУ: {res['oldest_license_date']}")
        self.stdout.write(f"2. Самая поздняя дата владения Camry: {res['latest_camry_ownership']}")
        self.stdout.write(
            "3. Кол-во машин у каждого водителя: "
            + str([(str(o), o.car_count) for o in res["cars_per_driver"]])
        )
        self.stdout.write(f"4. Кол-во машин по маркам: {list(res['cars_per_brand'])}")
        self.stdout.write(
            "5. Владельцы, отсортированные по дате ВУ: "
            + str([str(o) for o in res["owners_sorted_by_license"]])
        )
