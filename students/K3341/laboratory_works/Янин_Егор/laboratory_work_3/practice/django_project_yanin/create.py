from students.K3341.laboratory_works.Янин_Егор.laboratory_work_3.practice.django_project_yanin.project_first_app.models import CarOwner, Car, CarLicense, Having
from django.db.models import Count, Max, Min

Having.objects.all().delete()
CarLicense.objects.all().delete()
CarOwner.objects.all().delete()
Car.objects.all().delete()

new_owners = [
    {'name': "John", 'surname': "Doe"},
    {'name': "Jane", 'surname': "Smith"},
    {'name': "Alice", 'surname': "Johnson"},
    {'name': "Bob", 'surname': "Brown"},
    {'name': "Charlie", 'surname': "Davis"},
    {'name': "Eve", 'surname': "Miller"},
]

created_owners = []
for owner_data in new_owners:
    owner = CarOwner.objects.create(**owner_data)
    created_owners.append(owner)

new_cars = [
    {'gov_number': "ABC123", 'brand': "Toyota", 'model': "Camry", 'color': "Red"},
    {'gov_number': "XYZ789", 'brand': "Honda", 'model': "Civic", 'color': "Blue"},
    {'gov_number': "LMN456", 'brand': "Ford", 'model': "Focus", 'color': "Black"},
    {'gov_number': "DEF321", 'brand': "Chevrolet", 'model': "Malibu", 'color': "White"},
    {'gov_number': "GHI654", 'brand': "Nissan", 'model': "Altima", 'color': "Silver"}
]

created_cars = []
for car_data in new_cars:
    car = Car.objects.create(**car_data)
    created_cars.append(car)

new_car_licenses = [
    {'owner': created_owners[0], 'license_number': "L12345", 'license_type': "C", 'date_of_issue': "2022-01-15"},
    {'owner': created_owners[1], 'license_number': "L67890", 'license_type': "C", 'date_of_issue': "2021-05-20"},
    {'owner': created_owners[2], 'license_number': "L54321", 'license_type': "C", 'date_of_issue': "2020-09-10"},
    {'owner': created_owners[3], 'license_number': "L98765", 'license_type': "C", 'date_of_issue': "2019-12-05"},
    {'owner': created_owners[4], 'license_number': "L24680", 'license_type': "C", 'date_of_issue': "2023-03-25"},
    {'owner': created_owners[5], 'license_number': "L13579", 'license_type': "C", 'date_of_issue': "2022-07-30"}
]

for license_data in new_car_licenses:
    CarLicense.objects.create(**license_data)

new_having_dates = [
    {'start_date': "2022-01-15", 'end_date': "2023-01-15"},
    {'start_date': "2021-05-20", 'end_date': "2022-05-20"},
    {'start_date': "2020-09-10", 'end_date': "2021-09-10"},
    {'start_date': "2019-12-05", 'end_date': "2020-12-05"},
    {'start_date': "2023-03-25", 'end_date': None},
    {'start_date': "2022-07-30", 'end_date': None}
]

new_having_idx = [
    [0, 0, 3],
    [0, 1, 2],
    [0, 2, 5],
    [1, 0, 1],
    [2, 1, 0],
    [3, 3, 4],
    [3, 4, 1],
    [4, 4, 4],
    [5, 1, 4]
]

for owner_idx, car_idx, date_idx in new_having_idx:
    owner = created_owners[owner_idx]
    car = created_cars[car_idx]
    having_data = new_having_dates[date_idx]
    Having.objects.create(owner=owner, car=car, **having_data)

having_entries = Having.objects.all()
print("Владения:")
for entry in having_entries:
    print(f"Owner: {entry.owner.name} {entry.owner.surname},\
            Car: {entry.car.brand} {entry.car.model},\
            Start Date: {entry.start_date},\
            End Date: {entry.end_date}")

print("Все машины марки «Toyota»")
print(list(Car.objects.filter(brand="Toyota").values("id", "gov_number", "model")))

print("Все владельцы с именеи «Bob»")
print(list(CarOwner.objects.filter(name="Bob").values("id", "name", "surname")))

print("ID и удостоверение случайного владельца")
owner = CarOwner.objects.order_by("?").first()
if owner:
    owner_id = owner.id # type: ignore
    license_obj = CarLicense.objects.filter(owner_id=owner_id).first()
    print(owner_id, license_obj.license_number if license_obj 
          else "Удостоверение не найдено")

print("Все владельцы, у которых есть красные машины")
print(list(CarOwner.objects.filter(cars__color="Red").distinct()
           .values("id", "name", "surname")))

print("Все владельцы, у которых есть машины с 2022 года")
print(list(CarOwner.objects.filter(ownerships__start_date__year=2022).distinct()
           .values("id", "name", "surname")))

print("Дата выдачи самого старого удостоверения:")
oldest_license_date = CarLicense.objects.aggregate(date=Min("date_of_issue"))["date"]
print(oldest_license_date)

print("Самая поздняя дата окончания владения:")
existing_models = Car.objects.values_list("model", flat=True).distinct()
latest_ownership_date = Having.objects.filter(
    car__model__in=existing_models
    ).aggregate(date=Max("end_date"))["date"]
print(latest_ownership_date)

print("Количество машин у каждого владельца:")
owners_with_car_counts = CarOwner.objects.annotate(
    car_count=Count("cars", distinct=True)
    ).order_by("surname", "name")

for owner in owners_with_car_counts:
    print(f"{owner.name} {owner.surname}: {owner.car_count}") # type: ignore

print("Количество машин каждой марки:")
cars_by_brand = (
    Car.objects.values("brand")
    .annotate(car_count=Count("id"))
    .order_by("brand")
)

for item in cars_by_brand:
    print(f"{item['brand']}: {item['car_count']}")

print("Владельцы по дате выдачи удостоверения:")
owners_by_license_date = (
    CarOwner.objects.annotate(
        license_issue_date=Min("licenses__date_of_issue")
    ).order_by("license_issue_date", "surname", "name").distinct()
)

for owner in owners_by_license_date:
    print(
        f"{owner.name} {owner.surname}: "
        f"{owner.license_issue_date}" # type: ignore
    )