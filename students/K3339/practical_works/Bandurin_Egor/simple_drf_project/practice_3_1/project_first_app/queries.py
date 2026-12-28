from django.db.models import Count, Max, Min

from .models import Car, DriverLicense, Owner, Ownership


# Задание 2. Фильтрация и поиск по связям.
def toyotas():
    return Car.objects.filter(brand="Toyota")


def drivers_named_oleg():
    return Owner.objects.filter(first_name="Олег")


def random_license():
    owner_id = Owner.objects.order_by("?").values_list("pk", flat=True).first()
    return owner_id, DriverLicense.objects.get(owner_id=owner_id)


def red_car_owners():
    return Owner.objects.filter(cars__color="красный").distinct()


def owners_started_in_2010():
    return Owner.objects.filter(ownerships__start_date__year=2010).distinct()


# Задание 3. Агрегация, группировка и сортировка.
def oldest_license_date():
    return DriverLicense.objects.aggregate(oldest=Min("issue_date"))["oldest"]


def corolla_dates():
    return Ownership.objects.filter(car__model="Corolla").aggregate(
        last_start=Max("start_date"), last_end=Max("end_date")
    )


def cars_per_driver():
    return Owner.objects.annotate(car_count=Count("cars", distinct=True)).order_by("pk")


def cars_per_brand():
    return Car.objects.values("brand").annotate(car_count=Count("pk")).order_by("brand")


def drivers_by_issue_date():
    return (
        Owner.objects.annotate(issued=Min("licenses__issue_date"))
        .order_by("issued", "pk")
        .distinct()
    )
