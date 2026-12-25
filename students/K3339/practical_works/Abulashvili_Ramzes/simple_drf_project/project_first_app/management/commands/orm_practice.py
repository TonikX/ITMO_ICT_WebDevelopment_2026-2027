from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count, Max, Min

from project_first_app.models import Car, CarOwner, DrivingLicense, Ownership


class Command(BaseCommand):
    help = "Создаёт учебные записи и выводит результаты запросов практики 3.1."

    @transaction.atomic
    def handle(self, *args, **options):
        owners, cars = self.create_objects()
        self.stdout.write("Задание 1. Созданные владельцы, удостоверения и автомобили")
        for owner in CarOwner.objects.filter(pk__in=owners).prefetch_related("licenses", "cars"):
            numbers = ", ".join(sorted(lic.number for lic in owner.licenses.all()))
            self.stdout.write(f"{owner} | {numbers} | {', '.join(map(str, owner.cars.all()))}")

        owners = CarOwner.objects.filter(pk__in=owners)
        cars = Car.objects.filter(pk__in=cars)
        self.stdout.write("\nЗадание 2. Фильтрация")
        self.show("Toyota", cars.filter(brand="Toyota"))
        self.show("Водители по имени Олег", owners.filter(first_name="Олег"))
        owner_id = owners.order_by("?").values_list("pk", flat=True).first()
        license_obj = DrivingLicense.objects.filter(owner_id=owner_id).order_by("-issue_date", "-pk").first()
        self.stdout.write(f"Удостоверение водителя ID {owner_id}: {license_obj}")
        self.show("Владельцы красных машин", owners.filter(cars__color="Красный").distinct())
        self.show("Начало владения в 2024 году", owners.filter(ownerships__start_date__year=2024).distinct())

        self.stdout.write("\nЗадание 3. Агрегация и аннотация")
        oldest = DrivingLicense.objects.filter(owner__in=owners).aggregate(date=Min("issue_date"))
        latest = Ownership.objects.filter(car__in=cars, car__model_name="Corolla").aggregate(date=Max("end_date"))
        self.stdout.write(f"Самая ранняя выдача удостоверения: {oldest['date']}")
        self.stdout.write(f"Самая поздняя дата окончания владения Corolla: {latest['date']}")
        self.show("Количество автомобилей каждого владельца", (
            f"{owner}: {owner.car_count}" for owner in owners.annotate(car_count=Count("cars", distinct=True))
        ))
        by_brand = cars.values("brand").annotate(car_count=Count("pk")).order_by("brand")
        self.show("Количество автомобилей каждой марки", (
            f"{row['brand']}: {row['car_count']}" for row in by_brand
        ))
        by_issue = owners.annotate(first_issue=Min("licenses__issue_date")).order_by("first_issue", "pk").distinct()
        self.show("Владельцы по дате выдачи удостоверения", (
            f"{owner}: {owner.first_issue}" for owner in by_issue
        ))

    def show(self, title, rows):
        self.stdout.write(f"{title}: {', '.join(map(str, rows))}")

    def create_objects(self):
        car_data = [
            ("М101КС178", "Toyota", "Corolla", "Белый"),
            ("М102КС178", "Kia", "Rio", "Красный"),
            ("М103КС178", "Lada", "Vesta", "Серый"),
            ("М104КС178", "Toyota", "Camry", "Чёрный"),
            ("М105КС178", "Lada", "Granta", "Красный"),
        ]
        cars = [
            Car.objects.get_or_create(
                plate_number=plate, defaults={"brand": brand, "model_name": model, "color": color}
            )[0]
            for plate, brand, model, color in car_data
        ]
        owner_data = [
            ("oleg_belov", "Олег", "Белов", "русский", 2024, (0, 1)),
            ("irina_lebedeva", "Ирина", "Лебедева", "русская", 2024, (2,)),
            ("anton_kotov", "Антон", "Котов", "русский", 2024, (3, 4)),
            ("vera_fomina", "Вера", "Фомина", "русская", 2025, (0, 2)),
            ("dmitry_volkov", "Дмитрий", "Волков", "русский", 2025, (1,)),
            ("nina_zorina", "Нина", "Зорина", "русская", 2025, (3, 4)),
        ]
        owners = []
        for index, (username, name, surname, nationality, year, car_indexes) in enumerate(owner_data, 1):
            details = {
                "passport_number": f"0000 {index:06}",
                "home_address": f"Санкт-Петербург, ул. Учебная, д. {index}",
                "nationality": nationality,
            }
            owner, created = CarOwner.objects.get_or_create(
                username=username, defaults={"first_name": name, "last_name": surname, **details}
            )
            if created:
                owner.set_unusable_password()
                owner.save(update_fields=["password"])
            elif (owner.first_name, owner.last_name) == (name, surname) and not owner.has_usable_password():
                missing = {key: value for key, value in details.items() if not getattr(owner, key)}
                if missing:
                    CarOwner.objects.filter(pk=owner.pk).update(**missing)
            owners.append(owner.pk)
            DrivingLicense.objects.get_or_create(
                number=f"780001{index:04}",
                defaults={"owner": owner, "category": "B", "issue_date": date(2017 + index, 4, 12)},
            )
            for car_index in car_indexes:
                Ownership.objects.get_or_create(
                    owner=owner, car=cars[car_index], start_date=date(year, 1, 15),
                    defaults={"end_date": date(year, 12, 20)},
                )
        return owners, [car.pk for car in cars]
