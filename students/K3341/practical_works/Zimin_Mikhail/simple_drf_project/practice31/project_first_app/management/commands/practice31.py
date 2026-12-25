from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count, Max, Min

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership


CAR_DATA = [
    ("Toyota", "Camry", "красный"),
    ("Toyota", "Corolla", "серебристый"),
    ("Kia", "Rio", "белый"),
    ("Skoda", "Octavia", "красный"),
    ("Renault", "Logan", "синий"),
    ("Kia", "Ceed", "чёрный"),
]

OWNER_DATA = [
    ("Олег", "Смирнов", [0, 2]),
    ("Анна", "Волкова", [1]),
    ("Илья", "Морозов", [2, 4, 5]),
    ("Олег", "Кузнецов", [3]),
    ("Елена", "Орлова", [0, 4]),
    ("Мария", "Лебедева", [3, 5]),
    ("Никита", "Соколов", [1, 2]),
]


def date_in_utc(year, month, day):
    return datetime(year, month, day, tzinfo=timezone.utc)


@transaction.atomic
def create_data():
    user_model = get_user_model()
    cars = []
    for index, (brand, model_name, color) in enumerate(CAR_DATA, start=1):
        car, _ = Car.objects.get_or_create(
            plate_number=f"P31-{index:03d}",
            defaults={"brand": brand, "model_name": model_name, "color": color},
        )
        cars.append(car)

    owners = []
    for index, (first_name, last_name, car_indices) in enumerate(OWNER_DATA, start=1):
        user, created = user_model.objects.get_or_create(
            username=f"practice31_{index:02d}",
            defaults={"first_name": first_name, "last_name": last_name},
        )
        if created:
            user.set_unusable_password()
            user.save(update_fields=["password"])

        owner, _ = CarOwner.objects.get_or_create(user=user)
        owners.append(owner)
        DriverLicense.objects.get_or_create(
            owner=owner,
            number=f"P31-{index:04d}",
            defaults={"category": "B", "issued_at": date_in_utc(2004 + index, 2, 10)},
        )
        for offset, car_index in enumerate(car_indices):
            Ownership.objects.get_or_create(
                owner=owner,
                car=cars[car_index],
                defaults={"start_date": date_in_utc(2009 + index + offset, 6, 15)},
            )

    return [owner.pk for owner in owners], [car.pk for car in cars]


class Command(BaseCommand):
    help = "Создаёт учебные данные и показывает запросы из практики 3.1"

    def handle(self, *args, **options):
        owner_ids, car_ids = create_data()
        owners = CarOwner.objects.filter(pk__in=owner_ids).select_related("user")
        cars = Car.objects.filter(pk__in=car_ids)
        licenses = DriverLicense.objects.filter(owner_id__in=owner_ids)

        self.stdout.write("1. Созданные объекты")
        for owner in owners.order_by("pk").prefetch_related("licenses", "cars"):
            self.stdout.write(
                f"{owner}: {list(owner.licenses.all())}; {list(owner.cars.all())}"
            )

        self.stdout.write("\n2. Фильтрация")
        self.stdout.write(f"Toyota: {list(cars.filter(brand='Toyota'))}")
        self.stdout.write(f"Водители с именем Олег: {list(owners.filter(user__first_name='Олег'))}")

        sample_owner_id = owners.values_list("pk", flat=True).get(user__username="practice31_01")
        license_record = licenses.get(owner_id=sample_owner_id, number="P31-0001")
        self.stdout.write(f"Удостоверение владельца с id={sample_owner_id}: {license_record}")

        red_car_owners = owners.filter(cars__in=cars.filter(color="красный")).distinct()
        self.stdout.write(f"Владельцы красных машин: {list(red_car_owners)}")

        owners_since_2010 = owners.filter(
            ownerships__car__in=cars,
            ownerships__start_date__year=2010,
        ).distinct()
        self.stdout.write(f"Начали владеть автомобилем в 2010 году: {list(owners_since_2010)}")

        self.stdout.write("\n3. Агрегация и сортировка")
        oldest_license = licenses.aggregate(date=Min("issued_at"))["date"]
        latest_camry = cars.filter(model_name="Camry").aggregate(
            date=Max("ownerships__start_date")
        )["date"]
        self.stdout.write(f"Дата выдачи самого старого удостоверения: {oldest_license.date()}")
        self.stdout.write(f"Последнее начало владения Camry: {latest_camry.date()}")

        for owner in owners.annotate(car_count=Count("cars", distinct=True)).order_by("pk"):
            self.stdout.write(f"{owner}: {owner.car_count}")
        for row in cars.values("brand").annotate(car_count=Count("pk")).order_by("brand"):
            self.stdout.write(f"{row['brand']}: {row['car_count']}")

        ordered_owners = owners.annotate(license_date=Min("licenses__issued_at")).order_by(
            "license_date", "pk"
        )
        self.stdout.write("По дате выдачи удостоверения:")
        for owner in ordered_owners:
            self.stdout.write(f"{owner} ({owner.license_date.date()})")
