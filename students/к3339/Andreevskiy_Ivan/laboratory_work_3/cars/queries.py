"""Все запросы практики 3.1. Запуск: python manage.py practice31."""

from django.db.models import Count, Max, Min

from .models import Car, CarOwner, DrivingLicense, Ownership


def practice_queries():
    owner_id = CarOwner.objects.order_by("?").values_list("id", flat=True).first()
    return {
        "2.1 Машины Toyota": list(Car.objects.filter(brand="Toyota").values()),
        "2.2 Водители по имени Олег": list(CarOwner.objects.filter(first_name="Олег").values()),
        "2.3 Удостоверение случайного владельца": str(DrivingLicense.objects.get(owner_id=owner_id)),
        "2.4 Владельцы красных автомобилей": list(
            CarOwner.objects.filter(cars__color="красный").distinct().values()
        ),
        "2.5 Начало владения в 2010": list(
            CarOwner.objects.filter(ownerships__started_on__year=2010).distinct().values()
        ),
        "3.1 Самая ранняя выдача удостоверения": DrivingLicense.objects.aggregate(oldest=Min("issued_on")),
        "3.2 Самая поздняя дата владения Camry": Ownership.objects.filter(car__model="Camry").aggregate(
            latest=Max("ended_on")
        ),
        "3.3 Число автомобилей каждого водителя": list(
            CarOwner.objects.annotate(car_count=Count("cars", distinct=True)).values(
                "id", "first_name", "car_count"
            )
        ),
        "3.4 Число автомобилей каждой марки": list(
            Car.objects.values("brand").annotate(car_count=Count("id")).order_by("brand")
        ),
        "3.5 Владельцы по дате выдачи удостоверения": list(
            CarOwner.objects.order_by("license__issued_on", "id")
            .distinct()
            .values("id", "first_name", "license__issued_on")
        ),
    }
