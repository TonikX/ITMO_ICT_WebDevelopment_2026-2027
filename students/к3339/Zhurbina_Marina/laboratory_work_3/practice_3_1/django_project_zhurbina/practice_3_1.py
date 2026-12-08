from datetime import date

from django.db.models import Count, Max, Min

from project_first_app.models import Car, DriverLicense, Ownership, User

LINE = "=" * 70

print(LINE)
print("ЗАДАНИЕ 1. Создание объектов")
print(LINE)

if User.objects.filter(username="oleg_smirnov").exists():
    print("Данные задания 1 уже созданы ранее — создание пропущено.")
else:
    camry = Car(
        brand="Toyota", car_model="Camry", color="красный", plate_number="А123ВВ77"
    )
    camry.save()

    corolla = Car.objects.create(
        brand="Toyota", car_model="Corolla", color="белый", plate_number="В456ЕК77"
    )
    bmw = Car.objects.create(
        brand="BMW", car_model="X5", color="чёрный", plate_number="Е789КМ77"
    )
    vesta = Car.objects.create(
        brand="Lada", car_model="Vesta", color="серый", plate_number="К012МН77"
    )
    rio = Car.objects.create(
        brand="Kia", car_model="Rio", color="синий", plate_number="М345ОР77"
    )
    civic = Car.objects.create(
        brand="Honda", car_model="Civic", color="зелёный", plate_number="Н678СТ77"
    )

    oleg = User.objects.create(
        username="oleg_smirnov",
        first_name="Олег",
        last_name="Смирнов",
        birth_date=date(1985, 4, 12),
        passport_number="4510781234",
        home_address="г. Санкт-Петербург, ул. Невская, 5",
        nationality="русский",
    )
    marina = User.objects.create(
        username="marina_zhurbina",
        first_name="Марина",
        last_name="Журбина",
        birth_date=date(2004, 8, 30),
        passport_number="4510782345",
        home_address="г. Санкт-Петербург, ул. Итмовская, 9",
        nationality="русская",
    )
    ivan = User.objects.create(
        username="ivan_fedorov",
        first_name="Иван",
        last_name="Фёдоров",
        birth_date=date(1978, 1, 25),
        passport_number="4510783456",
        home_address="г. Москва, ул. Тверская, 1",
        nationality="русский",
    )
    anna = User.objects.create(
        username="anna_kuznetsova",
        first_name="Анна",
        last_name="Кузнецова",
        birth_date=date(1995, 11, 3),
        passport_number="4510784567",
        home_address="г. Казань, ул. Баумана, 12",
        nationality="русская",
    )
    petr = User.objects.create(
        username="petr_vasilev",
        first_name="Пётр",
        last_name="Васильев",
        birth_date=date(1990, 6, 17),
        passport_number="4510785678",
        home_address="г. Тверь, ул. Советская, 3",
        nationality="русский",
    )
    olga = User.objects.create(
        username="olga_novikova",
        first_name="Ольга",
        last_name="Новикова",
        birth_date=date(1972, 3, 8),
        passport_number="4510786789",
        home_address="г. Великий Новгород, ул. Новгородская, 7",
        nationality="русская",
    )
    dmitry = User.objects.create(
        username="dmitry_sokolov",
        first_name="Дмитрий",
        last_name="Соколов",
        birth_date=date(2000, 9, 21),
        passport_number="4510787890",
        home_address="г. Санкт-Петербург, ул. Пушкинская, 10",
        nationality="русский",
    )

    DriverLicense.objects.create(
        owner=oleg, number="7801234567", type="B", date_issued=date(2005, 6, 20)
    )
    DriverLicense.objects.create(
        owner=marina, number="7802345678", type="B", date_issued=date(2022, 7, 14)
    )
    DriverLicense.objects.create(
        owner=ivan, number="7703456789", type="C", date_issued=date(2003, 2, 11)
    )
    DriverLicense.objects.create(
        owner=anna, number="1604567890", type="B", date_issued=date(2015, 9, 30)
    )
    DriverLicense.objects.create(
        owner=petr, number="6905678901", type="B", date_issued=date(2012, 4, 22)
    )
    DriverLicense.objects.create(
        owner=olga, number="5306789012", type="D", date_issued=date(1998, 5, 15)
    )
    DriverLicense.objects.create(
        owner=dmitry, number="7807890123", type="A", date_issued=date(2020, 10, 5)
    )

    Ownership.objects.create(owner=oleg, car=camry, date_start=date(2016, 5, 10))
    Ownership.objects.create(owner=oleg, car=corolla, date_start=date(2019, 8, 2))
    Ownership.objects.create(owner=marina, car=civic, date_start=date(2021, 3, 27))
    Ownership.objects.create(owner=ivan, car=bmw, date_start=date(2010, 7, 19))
    Ownership.objects.create(owner=anna, car=vesta, date_start=date(2014, 11, 5))
    Ownership.objects.create(owner=anna, car=rio, date_start=date(2018, 2, 14))
    Ownership.objects.create(owner=petr, car=camry, date_start=date(2020, 6, 1))
    Ownership.objects.create(owner=olga, car=bmw, date_start=date(2008, 4, 7))

    dmitry.cars.add(vesta, through_defaults={"date_start": date(2022, 1, 15)})
    dmitry.cars.add(rio, through_defaults={"date_start": date(2023, 5, 9)})
    dmitry.cars.add(corolla, through_defaults={"date_start": date(2025, 2, 28)})

    print("Создано 7 автовладельцев, 6 автомобилей, 7 удостоверений, 11 владений.")
    print("Новые владельцы:")
    for u in User.objects.filter(
        username__in=[
            "oleg_smirnov",
            "marina_zhurbina",
            "ivan_fedorov",
            "anna_kuznetsova",
            "petr_vasilev",
            "olga_novikova",
            "dmitry_sokolov",
        ]
    ):
        print("  ", u)
    print("Новые автомобили:")
    for c in Car.objects.filter(brand__in=["Toyota", "BMW", "Lada", "Kia", "Honda"]):
        print("  ", c)

print()
print(LINE)
print("ЗАДАНИЕ 2. Простые запросы (фильтрация)")
print(LINE)

print("\n2.1. Все машины марки Toyota:")
for car in Car.objects.filter(brand="Toyota"):
    print("  ", car)

print("\n2.2. Все водители с именем «Олег»:")
for user in User.objects.filter(first_name="Олег"):
    print("  ", user)

print("\n2.3. Удостоверение случайного владельца (2 запроса: по id):")
random_owner = (
    User.objects.filter(licenses__isnull=False).distinct().order_by("?").first()
)
print("  Случайный владелец:", random_owner, "| id =", random_owner.id)
license_by_id = DriverLicense.objects.get(owner_id=random_owner.id)
print(
    "  Его удостоверение (get по owner_id):",
    license_by_id,
    "| выдано:",
    license_by_id.date_issued,
)

print("\n2.4. Все владельцы красных машин:")
for user in User.objects.filter(cars__color="красный").distinct():
    print("  ", user)

print(
    "\n2.5. Владельцы, чей год владения начинается с 2010 (ownerships__date_start__year__gte=2010):"
)
for user in User.objects.filter(ownerships__date_start__year__gte=2010).distinct():
    print("  ", user)

print()
print(LINE)
print("ЗАДАНИЕ 3. Агрегация и аннотация")
print(LINE)

result = DriverLicense.objects.aggregate(oldest_license=Min("date_issued"))
print("\n3.1. Дата выдачи самого старшего удостоверения:", result["oldest_license"])

print("\n3.2. Самая поздняя дата владения по каждой модели машины:")
stats = (
    Ownership.objects.values("car__car_model")
    .annotate(latest_date=Max("date_start"))
    .order_by("car__car_model")
)
for row in stats:
    print(f"   {row['car__car_model']:<10} -> {row['latest_date']}")

print("\n3.3. Количество машин у каждого водителя:")
owners = User.objects.annotate(cars_count=Count("ownerships")).order_by("pk")
for owner in owners:
    print(f"   {str(owner):<30} -> {owner.cars_count} маш.")

print("\n3.4. Количество машин каждой марки:")
by_brand = (
    Car.objects.values("brand").annotate(cars_count=Count("id")).order_by("brand")
)
for row in by_brand:
    print(f"   {row['brand']:<10} -> {row['cars_count']} шт.")

print("\n3.5. Автовладельцы по дате выдачи удостоверения (от ранних к поздним):")
sorted_owners = (
    User.objects.filter(licenses__isnull=False)
    .order_by("licenses__date_issued")
    .distinct()
)
for owner in sorted_owners:
    lic = DriverLicense.objects.get(owner=owner)
    print(f"   {str(owner):<30} удостоверение выдано {lic.date_issued}")
