"""Выполнить из simple_drf_project: python manage.py shell -c "from practice_3_1 import run; run()"."""

from django.contrib.auth.hashers import make_password
from django.db import transaction
from django.db.models import Count, F, Max, Min

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership


@transaction.atomic
def create_examples():
    people = [
        # Логин, имя, фамилия, номер удостоверения, дата выдачи.
        ("mironov", "Олег", "Миронов", "7800003101", "2008-05-14"),
        ("belova", "Анна", "Белова", "7800003102", "2013-09-10"),
        ("volkov", "Илья", "Волков", "7800003103", "2019-02-01"),
        ("sokolov", "Олег", "Соколов", "7800003104", "2006-08-21"),
        ("orlova", "Мария", "Орлова", "7800003105", "2014-04-17"),
        ("lebedeva", "Вера", "Лебедева", "7800003106", "2011-07-26"),
    ]
    owners = {}
    for login, first, last, number, issued in people:
        owner, _ = CarOwner.objects.get_or_create(
            username=f"practice31_{login}",
            defaults={"first_name": first, "last_name": last, "password": make_password(None)},
        )
        DriverLicense.objects.get_or_create(
            owner=owner, number=number, defaults={"kind": "B", "issue_date": issued}
        )
        owners[login] = owner

    vehicles = [
        ("А101АА78", "Toyota", "Camry", "красный"),
        ("В202ВВ78", "Kia", "Rio", "белый"),
        ("С303СС78", "Toyota", "Corolla", "красный"),
        ("Е404ЕЕ78", "Lada", "Vesta", "серый"),
        ("К505КК78", "Ford", "Focus", "синий"),
        ("М606ММ78", "Kia", "Ceed", "чёрный"),
    ]
    cars = {}
    for plate, brand, model, color in vehicles:
        cars[plate], _ = Car.objects.get_or_create(
            plate=plate, defaults={"brand": brand, "model_name": model, "color": color}
        )

    periods = [
        ("mironov", "А101АА78", "2010-03-05", "2015-03-01"),
        ("mironov", "В202ВВ78", "2018-04-01", None),
        ("mironov", "С303СС78", "2021-01-15", None),
        ("belova", "А101АА78", "2015-03-02", "2022-10-10"),
        ("belova", "Е404ЕЕ78", "2019-09-01", None),
        ("volkov", "А101АА78", "2022-10-11", None),
        ("sokolov", "К505КК78", "2010-10-12", "2017-06-30"),
        ("sokolov", "М606ММ78", "2017-07-01", None),
        ("orlova", "К505КК78", "2017-07-01", None),
        ("lebedeva", "С303СС78", "2012-02-01", "2020-12-31"),
    ]
    for login, plate, start, end in periods:
        Ownership.objects.get_or_create(
            owner=owners[login], car=cars[plate], start_date=start, defaults={"end_date": end}
        )

    print("1. Созданные объекты и периоды владения")
    for owner in owners.values():
        show(f"{owner} — удостоверения", owner.licenses.order_by("issue_date"))
        for period in owner.ownership_set.select_related("car").order_by("start_date"):
            print(f"  {period.car}, {period.car.color}: {period.start_date} — {period.end_date or 'по настоящее время'}")


def show(label, rows):
    print(f"{label}: " + ", ".join(str(row) for row in rows))


def filter_examples():
    print("\n2. Фильтрация")
    show("Toyota", Car.objects.filter(brand="Toyota").order_by("model_name"))
    show("Водители с именем Олег", CarOwner.objects.filter(first_name="Олег").order_by("last_name"))

    # Выбираем только владельцев с удостоверением. Модель из 2.1 допускает несколько.
    owner_id = (
        CarOwner.objects.filter(pk__in=DriverLicense.objects.values("owner_id"))
        .order_by("?").values_list("pk", flat=True).first()
    )
    license_obj = DriverLicense.objects.filter(owner_id=owner_id).earliest("issue_date", "pk")
    print(f"Удостоверение владельца с id={owner_id}: {license_obj} (категория {license_obj.kind})")

    red = CarOwner.objects.filter(cars__color="красный").distinct().order_by("last_name")
    show("Владельцы красных автомобилей", red)
    since_2010 = CarOwner.objects.filter(ownership__start_date__year=2010).distinct().order_by("last_name")
    show("Начали владеть автомобилем в 2010 году", since_2010)


def aggregate_examples():
    print("\n3. Агрегация, группировка и сортировка")
    oldest = DriverLicense.objects.aggregate(issued=Min("issue_date"))
    print("Самое раннее удостоверение:", oldest["issued"])

    dates = Ownership.objects.filter(car__brand="Toyota", car__model_name="Camry").aggregate(
        last_start=Max("start_date"), last_end=Max("end_date")
    )
    print("Toyota Camry — последнее начало владения:", dates["last_start"])
    print("Toyota Camry — последнее окончание владения:", dates["last_end"])

    print("Количество разных автомобилей за всё время по водителям:")
    for owner in CarOwner.objects.annotate(total=Count("cars", distinct=True)).order_by("last_name"):
        print(f"  {owner}: {owner.total}")

    print("Количество автомобилей по маркам:")
    for row in Car.objects.values("brand").annotate(total=Count("pk")).order_by("brand"):
        print(f"  {row['brand']}: {row['total']}")

    print("Владельцы по дате первого удостоверения:")
    ordered = CarOwner.objects.annotate(first_issue=Min("licenses__issue_date")).order_by(
        F("first_issue").asc(nulls_last=True), "last_name", "pk"
    ).distinct()
    for owner in ordered:
        print(f"  {owner.first_issue or 'без удостоверения'} — {owner}")


def run():
    create_examples()
    filter_examples()
    aggregate_examples()
