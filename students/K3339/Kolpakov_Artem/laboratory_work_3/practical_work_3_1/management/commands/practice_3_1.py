from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count, Max, Min

from practical_work_3_1.models import Car, DrivingLicense, Owner, Ownership


class Command(BaseCommand):
    help = "Практика 3.1: создание данных, фильтрация, агрегация и аннотация."

    @transaction.atomic
    def handle(self, *args, **options):
        # Задание 1: шесть автомобилей и семь владельцев.
        car_data = [
            ("Toyota", "Camry", "красный", "А101АА78"),
            ("Toyota", "Corolla", "белый", "А102АА78"),
            ("Lada", "Vesta", "красный", "А103АА78"),
            ("Kia", "Rio", "синий", "А104АА78"),
            ("Skoda", "Octavia", "чёрный", "А105АА78"),
            ("Renault", "Logan", "серый", "А106АА78"),
        ]
        cars = []
        for brand, model, color, plate in car_data:
            car, _ = Car.objects.get_or_create(
                plate_number=plate, defaults={"brand": brand, "model": model, "color": color},
            )
            cars.append(car)

        owner_data = [
            ("Олег", "Иванов"), ("Анна", "Петрова"), ("Иван", "Сидоров"),
            ("Мария", "Орлова"), ("Павел", "Соколов"), ("Елена", "Волкова"),
            ("Дмитрий", "Смирнов"),
        ]
        owners = []
        for index, (first_name, last_name) in enumerate(owner_data):
            owner, _ = Owner.objects.get_or_create(
                first_name=first_name, last_name=last_name,
                birth_date=date(1980 + index, 5, 15),
            )
            DrivingLicense.objects.get_or_create(
                owner=owner,
                defaults={"number": f"780000{index:04}", "issued_at": date(2005 + index, 6, 1)},
            )
            # У каждого владельца от одной до трёх записей в таблице владения.
            for offset in range(1 + index % 3):
                Ownership.objects.get_or_create(
                    owner=owner, car=cars[(index + offset) % len(cars)],
                    start_date=date(2010 + index, 7, 1),
                )
            owners.append(owner)

        self.show("1. Созданные владельцы", Owner.objects.values())
        self.show("Созданные автомобили", Car.objects.values())
        self.show("Удостоверения", DrivingLicense.objects.values())
        self.show("Записи владения", Ownership.objects.values())

        # Задание 2: фильтрация, в том числе через связанные таблицы.
        self.show("2.1. Машины Toyota", Car.objects.filter(brand="Toyota").values())
        self.show("2.2. Водители по имени Олег", Owner.objects.filter(first_name="Олег").values())
        owner_id = owners[0].id
        license_object = DrivingLicense.objects.get(owner_id=owner_id)
        self.stdout.write(f"2.3. Удостоверение владельца {owner_id}: {license_object}")
        self.show("2.4. Владельцы красных машин", Owner.objects.filter(cars__color="красный").distinct().values())
        self.show("2.5. Владение началось в 2010 году", Owner.objects.filter(
            ownerships__start_date__year=2010,
        ).distinct().values())

        # Задание 3: Min, Max, Count, values, annotate, order_by и distinct.
        self.stdout.write(f"3.1. Самое старое удостоверение: {DrivingLicense.objects.aggregate(Min('issued_at'))}")
        self.stdout.write(f"3.2. Последняя дата начала владения Camry: {Ownership.objects.filter(car__model='Camry').aggregate(Max('start_date'))}")
        self.show("3.3. Число машин у каждого водителя", Owner.objects.annotate(
            cars_count=Count("cars", distinct=True),
        ).values("id", "first_name", "last_name", "cars_count"))
        self.show("3.4. Число машин каждой марки", Car.objects.values("brand").annotate(
            cars_count=Count("id"),
        ).order_by("brand"))
        self.show("3.5. Владельцы по дате выдачи удостоверения", Owner.objects.order_by(
            "license__issued_at", "id",
        ).distinct().values("id", "first_name", "last_name", "license__issued_at"))

    def show(self, title, queryset):
        self.stdout.write(f"\n{title}")
        for row in queryset:
            self.stdout.write(str(row))
