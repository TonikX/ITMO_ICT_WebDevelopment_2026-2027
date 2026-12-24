from datetime import date
from django.db.models import Min, Max, Count
from project_first_app.models import CarOwner, Car, DriverLicense, Ownership


# Очистка тестовых данных перед запуском
Ownership.objects.all().delete()
DriverLicense.objects.all().delete()
Car.objects.all().delete()
CarOwner.objects.filter(is_superuser=False).delete()

# Задание 1. Создаём 7 автовладельцев (два способа: через .save() и через create_user)
owner1 = CarOwner(
    username="oleg_ivanov",
    first_name="Олег",
    last_name="Иванов",
    birth_date=date(1985, 3, 14),
    passport_number="4010 111111",
    home_address="Санкт-Петербург, пр. Просвещения, 10",
    nationality="РФ",
)
owner1.set_password("pass12345")
owner1.save()

owner2 = CarOwner.objects.create_user(
    username="oleg_petrov",
    password="pass12345",
    first_name="Олег",
    last_name="Петров",
    birth_date=date(1992, 7, 22),
    passport_number="4012 222222",
    home_address="Санкт-Петербург, ул. Савушкина, 25",
    nationality="РФ",
)
owner3 = CarOwner.objects.create_user(
    username="anna_sidorova",
    password="pass12345",
    first_name="Анна",
    last_name="Сидорова",
    birth_date=date(1990, 11, 5),
    passport_number="4011 333333",
    home_address="Санкт-Петербург, Невский пр., 88",
    nationality="РФ",
)
owner4 = CarOwner.objects.create_user(
    username="dmitry_smirnov",
    password="pass12345",
    first_name="Дмитрий",
    last_name="Смирнов",
    birth_date=date(1988, 1, 19),
    passport_number="4009 444444",
    home_address="Санкт-Петербург, Московский пр., 140",
    nationality="РФ",
)
owner5 = CarOwner.objects.create_user(
    username="maria_kozlova",
    password="pass12345",
    first_name="Мария",
    last_name="Козлова",
    birth_date=date(1995, 6, 30),
    passport_number="4015 555555",
    home_address="Санкт-Петербург, Большой пр. П.С., 42",
    nationality="РФ",
)
owner6 = CarOwner.objects.create_user(
    username="alexey_morozov",
    password="pass12345",
    first_name="Алексей",
    last_name="Морозов",
    birth_date=date(1982, 9, 12),
    passport_number="4005 666666",
    home_address="Санкт-Петербург, пр. Энгельса, 55",
    nationality="РФ",
)
owner7 = CarOwner.objects.create_user(
    username="elena_volkova",
    password="pass12345",
    first_name="Елена",
    last_name="Волкова",
    birth_date=date(1998, 4, 3),
    passport_number="4018 777777",
    home_address="Санкт-Петербург, ул. Марата, 12",
    nationality="РФ",
)

# 2. Создаём 6 автомобилей
car1 = Car.objects.create(state_number="А101АА78", brand="Toyota", model_name="Camry", color="Красный")
car2 = Car.objects.create(state_number="В202ВВ78", brand="Toyota", model_name="RAV4", color="Белый")
car3 = Car.objects.create(state_number="С303СС78", brand="BMW", model_name="X5", color="Чёрный")
car4 = Car.objects.create(state_number="Е404ЕЕ78", brand="Mazda", model_name="CX-5", color="Красный")
car5 = Car.objects.create(state_number="К505КК78", brand="Audi", model_name="A4", color="Синий")
car6 = Car.objects.create(state_number="М606ММ78", brand="Toyota", model_name="Camry", color="Серый")

# 3. Назначаем водительское удостоверение каждому автовладельцу
DriverLicense.objects.create(owner=owner1, license_number="7801000001", type="B", issue_date=date(2005, 6, 10))
DriverLicense.objects.create(owner=owner2, license_number="7801000002", type="B", issue_date=date(2012, 8, 15))
DriverLicense.objects.create(owner=owner3, license_number="7801000003", type="B", issue_date=date(2010, 4, 20))
DriverLicense.objects.create(owner=owner4, license_number="7801000004", type="C", issue_date=date(2008, 11, 1))
DriverLicense.objects.create(owner=owner5, license_number="7801000005", type="B", issue_date=date(2016, 2, 28))
DriverLicense.objects.create(owner=owner6, license_number="7801000006", type="A", issue_date=date(2003, 5, 17))
DriverLicense.objects.create(owner=owner7, license_number="7801000007", type="B", issue_date=date(2019, 9, 9))

# 4. Привязываем машины каждому владельцу (через Ownership и через .add())
Ownership.objects.create(owner=owner1, car=car1, start_date=date(2008, 5, 1), end_date=date(2015, 5, 1))
Ownership.objects.create(owner=owner1, car=car2, start_date=date(2016, 3, 10), end_date=None)

Ownership.objects.create(owner=owner2, car=car3, start_date=date(2014, 7, 15), end_date=None)

Ownership.objects.create(owner=owner3, car=car4, start_date=date(2010, 9, 1), end_date=date(2019, 1, 20))
Ownership.objects.create(owner=owner3, car=car5, start_date=date(2019, 2, 1), end_date=None)
Ownership.objects.create(owner=owner3, car=car1, start_date=date(2020, 6, 12), end_date=None)

Ownership.objects.create(owner=owner4, car=car6, start_date=date(2009, 10, 5), end_date=date(2013, 10, 5))

Ownership.objects.create(owner=owner5, car=car2, start_date=date(2018, 4, 22), end_date=date(2021, 8, 14))
Ownership.objects.create(owner=owner5, car=car4, start_date=date(2021, 9, 1), end_date=None)

Ownership.objects.create(owner=owner6, car=car3, start_date=date(2007, 1, 15), end_date=date(2012, 12, 31))

# Добавление через M2M-метод .add() с заполнением полей промежуточной модели Ownership
owner7.cars.add(car5, through_defaults={"start_date": date(2022, 5, 20), "end_date": None})
owner7.cars.add(car6, through_defaults={"start_date": date(2023, 11, 3), "end_date": None})

print("=== ЗАДАНИЕ 1: СОЗДАННЫЕ ОБЪЕКТЫ ===")
print("Автовладельцы:", list(CarOwner.objects.filter(is_superuser=False)))
print("Автомобили:", list(Car.objects.all()))
print("Удостоверения:", list(DriverLicense.objects.all()))
print("Владения:", list(Ownership.objects.all()))


# Задание 2. Фильтрация
print("\n=== ЗАДАНИЕ 2: ФИЛЬТРАЦИЯ ===")

# 2.1. Все машины марки «Toyota»
toyota_cars = Car.objects.filter(brand="Toyota")
print("1. Машины Toyota:", list(toyota_cars))

# 2.2. Все водители с именем «Олег»
oleg_owners = CarOwner.objects.filter(first_name="Олег")
print("2. Водители с именем Олег:", list(oleg_owners))

# 2.3. Случайный владелец -> его id -> экземпляр удостоверения как объект модели
random_owner = CarOwner.objects.filter(licenses__isnull=False).order_by("?").first()
random_owner_id = random_owner.id
owner_license = DriverLicense.objects.get(owner_id=random_owner_id)
print(f"3. Случайный владелец id={random_owner_id} ({random_owner}) -> ВУ:", owner_license)

# 2.4. Все владельцы красных машин (через related_name='ownerships')
red_car_owners = CarOwner.objects.filter(ownerships__car__color="Красный").distinct()
print("4. Владельцы красных машин:", list(red_car_owners))

# 2.5. Все владельцы, чей год начала владения машиной начинается с 2010
owners_from_2010 = CarOwner.objects.filter(ownerships__start_date__year__gte=2010).distinct()
print("5. Владельцы с годом начала владения >= 2010:", list(owners_from_2010))


# Задание 3. Агрегация, аннотация и сортировка
print("\n=== ЗАДАНИЕ 3: АГРЕГАЦИЯ И АННОТАЦИЯ ===")

# 3.1. Дата выдачи самого старшего (раннего) водительского удостоверения
oldest_license = DriverLicense.objects.aggregate(oldest_issue_date=Min("issue_date"))
print("1. Дата выдачи самого старшего ВУ:", oldest_license)

# 3.2. Самая поздняя дата начала владения машиной модели «Camry»
latest_camry = Ownership.objects.filter(car__model_name="Camry").aggregate(
    latest_start_date=Max("start_date")
)
print("2. Самая поздняя дата владения Camry:", latest_camry)

# 3.3. Количество машин для каждого водителя
owners_car_counts = CarOwner.objects.filter(is_superuser=False).annotate(
    cars_count=Count("cars", distinct=True)
)
print("3. Количество машин для каждого водителя:")
for owner in owners_car_counts:
    print(f"   {owner}: {owner.cars_count}")

# 3.4. Количество машин каждой марки
cars_by_brand = Car.objects.values("brand").annotate(count=Count("id")).order_by("-count")
print("4. Количество машин каждой марки:", list(cars_by_brand))

# 3.5. Сортировка всех автовладельцев по дате выдачи удостоверения (с distinct)
sorted_owners = CarOwner.objects.filter(licenses__isnull=False).order_by(
    "licenses__issue_date"
).distinct()
print("5. Автовладельцы, отсортированные по дате выдачи ВУ:")
for owner in sorted_owners:
    lic = owner.licenses.order_by("issue_date").first()
    print(f"   {owner} — {lic.issue_date}")