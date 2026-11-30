"""Reproducible ORM inserts and all ten queries from practice 3.1."""

from datetime import date

from django.db import transaction
from django.db.models import Count, Max, Min

from project_first_app.models import Car, DriverLicense, Ownership, User


@transaction.atomic
def seed_owners() -> None:
    """Create six owners, six licenses, six cars and eight ownership periods."""
    people = [
        ("Олег", "Иванов"),
        ("Анна", "Петрова"),
        ("Олег", "Сидоров"),
        ("Мария", "Смирнова"),
        ("Павел", "Орлов"),
        ("Ирина", "Волкова"),
    ]
    vehicles = [
        ("А101АА78", "Toyota", "Camry", "Красный"),
        ("А102АА78", "Toyota", "Corolla", "Синий"),
        ("А103АА78", "Ford", "Focus", "Красный"),
        ("А104АА78", "BMW", "320", "Чёрный"),
        ("А105АА78", "Lada", "Vesta", "Белый"),
        ("А106АА78", "Audi", "A4", "Серый"),
    ]
    owners, cars = [], []
    for index, (first_name, last_name) in enumerate(people, start=1):
        owner, created = User.objects.get_or_create(
            username=f"owner_{index}",
            defaults={
                "first_name": first_name,
                "last_name": last_name,
                "email": f"owner{index}@example.com",
                "birth_date": date(1980 + index, 3, 10),
                "passport_number": f"400000000{index}",
                "address": f"Учебная улица, {index}",
                "nationality": "Россия",
            },
        )
        if created:
            owner.set_unusable_password()
            owner.save(update_fields=["password"])
        owner.full_clean()
        owners.append(owner)
        DriverLicense.objects.get_or_create(
            number=f"780000000{index}",
            defaults={"owner": owner, "category": "B", "issue_date": date(2007 + index, 6, 1)},
        )
    for plate, brand, model_name, color in vehicles:
        car, _ = Car.objects.get_or_create(
            plate_number=plate, defaults={"brand": brand, "model_name": model_name, "color": color}
        )
        cars.append(car)
    for index, (owner, car) in enumerate(zip(owners, cars, strict=True)):
        Ownership.objects.get_or_create(
            owner=owner,
            car=car,
            start_date=date(2012 + index, 1, 1),
            defaults={"end_date": date(2024, 1, 1) if index == 0 else None},
        )
    for car, start, end in [
        (cars[1], date(2010, 1, 1), date(2010, 12, 31)),
        (cars[2], date(2011, 1, 1), date(2011, 12, 31)),
    ]:
        Ownership.objects.get_or_create(
            owner=owners[0], car=car, start_date=start, defaults={"end_date": end}
        )


def query_results() -> dict:
    """Evaluate the five filters and five aggregation/annotation tasks."""
    owner = User.objects.filter(username__startswith="owner_").order_by("pk").first()
    license_for_owner = (
        DriverLicense.objects.filter(owner_id=owner.pk).order_by("pk").first() if owner else None
    )
    return {
        "toyota": list(Car.objects.filter(brand="Toyota").values("plate_number", "model_name")),
        "oleg": list(User.objects.filter(first_name="Олег").values_list("username", flat=True)),
        "license_for_owner": str(license_for_owner) if license_for_owner else None,
        "red_car_owners": list(
            User.objects.filter(cars__color="Красный")
            .distinct()
            .order_by("username")
            .values_list("username", flat=True)
        ),
        "owners_since_2010": list(
            User.objects.filter(ownership__start_date__year=2010)
            .distinct()
            .order_by("username")
            .values_list("username", flat=True)
        ),
        "oldest_license": DriverLicense.objects.aggregate(oldest=Min("issue_date"))["oldest"],
        "latest_camry_ownership": Ownership.objects.filter(car__model_name="Camry").aggregate(
            latest_start=Max("start_date"), latest_end=Max("end_date")
        ),
        "cars_per_owner": list(
            User.objects.filter(username__startswith="owner_")
            .annotate(car_count=Count("cars", distinct=True))
            .order_by("username")
            .values("username", "car_count")
        ),
        "cars_per_brand": list(
            Car.objects.values("brand").annotate(car_count=Count("id")).order_by("brand")
        ),
        "owners_by_license": list(
            User.objects.filter(driverlicense__isnull=False)
            .annotate(first_license=Min("driverlicense__issue_date"))
            .order_by("first_license", "pk")
            .distinct()
            .values("username", "first_license")
        ),
    }
