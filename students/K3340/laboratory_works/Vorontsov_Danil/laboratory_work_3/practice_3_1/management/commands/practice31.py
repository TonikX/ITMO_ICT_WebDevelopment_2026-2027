from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count, Max, Min

from practice_3_1.models import Car, CarOwner, DriverLicense, Ownership


OWNERS = [
    ("oleg_ivanov", "Олег", "Иванов", 2007),
    ("anna_sokolova", "Анна", "Соколова", 2008),
    ("oleg_karpov", "Олег", "Карпов", 2009),
    ("maria_belova", "Мария", "Белова", 2010),
    ("nikita_orlov", "Никита", "Орлов", 2011),
    ("olga_volkova", "Ольга", "Волкова", 2013),
    ("pavel_gromov", "Павел", "Громов", 2014),
]
CARS = [
    ("А101АА78", "Toyota", "Corolla", "красный"),
    ("В202ВВ78", "Toyota", "Camry", "серебристый"),
    ("С303СС78", "Kia", "Rio", "красный"),
    ("Е404ЕЕ78", "Skoda", "Octavia", "синий"),
    ("К505КК78", "Honda", "Civic", "белый"),
    ("М606ММ78", "Lada", "Vesta", "чёрный"),
]
# Для каждого автомобиля даты смены владельца идут по порядку.
OWNERSHIP_HISTORY = [
    [(0, 2010), (1, 2016)],
    [(0, 2011), (2, 2017)],
    [(2, 2010), (3, 2018)],
    [(3, 2011), (4, 2019)],
    [(4, 2012), (5, 2020)],
    [(5, 2014), (6, 2021)],
]


class Command(BaseCommand):
    help = "Выполняет три задания практики 3.1 и печатает результаты."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Задание 1. Владельцы, автомобили и удостоверения")
        loaded_owner_ids = []
        for i, (username, first, last, license_year) in enumerate(OWNERS, start=1):
            owner, created = CarOwner.objects.get_or_create(
                username=username, defaults={"first_name": first, "last_name": last},
            )
            if created:
                owner.set_unusable_password()
                owner.save(update_fields=["password"])
            loaded_owner_ids.append(owner.pk)
            DriverLicense.objects.get_or_create(
                number=f"LAB31{i:04d}",
                defaults={"owner": owner, "category": "B", "issue_date": date(license_year, 5, 12)},
            )

        for (plate, brand, model, color), history in zip(CARS, OWNERSHIP_HISTORY, strict=True):
            car, _ = Car.objects.get_or_create(
                plate=plate, defaults={"brand": brand, "model": model, "color": color},
            )
            for position, (owner_index, year) in enumerate(history):
                next_year = history[position + 1][1] if position + 1 < len(history) else None
                Ownership.objects.get_or_create(
                    owner_id=loaded_owner_ids[owner_index],
                    car=car,
                    start_date=date(year, 1, 1),
                    defaults={"end_date": date(next_year - 1, 12, 31) if next_year else None},
                )

        owners = CarOwner.objects.filter(pk__in=loaded_owner_ids)
        cars = Car.objects.filter(plate__in=[car[0] for car in CARS])
        licenses = DriverLicense.objects.filter(owner__in=owners)
        for owner in owners.prefetch_related("cars", "licenses").order_by("pk"):
            self.stdout.write(
                f"{owner}: {owner.licenses.all()[0]}; "
                + ", ".join(str(car) for car in owner.cars.all())
            )

        self.stdout.write("\nЗадание 2. Фильтрация")
        self.show("Автомобили Toyota", cars.filter(brand="Toyota"))
        self.show("Водители по имени Олег", owners.filter(first_name="Олег"))
        random_owner = owners.order_by("?").first()
        self.show(f"Удостоверение водителя с id {random_owner.pk}", [licenses.get(owner_id=random_owner.pk)])
        self.show("Владельцы красных автомобилей", owners.filter(cars__color="красный").distinct())
        self.show("Владельцы с началом владения в 2010 году",
                  owners.filter(ownerships__start_date__year=2010).distinct())

        self.stdout.write("\nЗадание 3. Агрегация и сортировка")
        earliest = licenses.aggregate(date=Min("issue_date"))["date"]
        latest = Ownership.objects.filter(car__model="Corolla").aggregate(date=Max("start_date"))["date"]
        self.stdout.write(f"Самая ранняя дата выдачи: {earliest}")
        self.stdout.write(f"Последнее начало владения Corolla: {latest}")
        counts = owners.annotate(car_count=Count("cars", distinct=True)).order_by("last_name", "pk")
        self.show("Количество автомобилей у водителей", [f"{owner}: {owner.car_count}" for owner in counts])
        by_brand = cars.order_by("brand").values("brand").annotate(car_count=Count("pk"))
        self.show("Количество автомобилей по маркам", [f"{row['brand']}: {row['car_count']}" for row in by_brand])
        by_issue = owners.annotate(first_issue=Min("licenses__issue_date")).order_by("first_issue", "pk").distinct()
        self.show("Водители по дате выдачи", [f"{owner}: {owner.first_issue}" for owner in by_issue])

    def show(self, heading, entries):
        self.stdout.write(f"{heading}: " + ", ".join(map(str, entries)))
