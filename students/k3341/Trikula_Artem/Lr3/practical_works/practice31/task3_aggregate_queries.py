from django.db.models import Count, Max, Min

from .task1_create_objects import show


def run_aggregates(owner_rows, car_rows, licenses, ownerships):
    show(
        "C1. Самая ранняя выдача",
        licenses.aggregate(earliest=Min("issued_on"))["earliest"],
    )
    show(
        "C2. Последнее начало владения Corolla",
        ownerships.filter(car__model_name="Corolla").aggregate(
            latest=Max("start_date")
        )["latest"],
    )
    show(
        "C3. Автомобили по владельцам",
        list(
            owner_rows.annotate(car_count=Count("cars", distinct=True))
            .order_by("username")
            .values_list("username", "car_count")
        ),
    )
    show(
        "C4. Автомобили по маркам",
        list(
            car_rows.values("brand").annotate(car_count=Count("pk")).order_by("brand")
        ),
    )
    show(
        "C5. Владельцы по дате выдачи",
        list(
            owner_rows.annotate(first_issued_on=Min("licenses__issued_on"))
            .order_by("first_issued_on", "pk")
            .values_list("username", "first_issued_on")
            .distinct()
        ),
    )
