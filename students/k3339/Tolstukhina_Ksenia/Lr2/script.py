import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "racing_site.settings")
django.setup()

from django.db.models import Count, Max
from datetime import datetime
from races.models import User, Auto, Race, Registration

print("Создание объектов")
users_data = [
    {"username": "alex_racer", "first_name": "Алексей", "last_name": "Петров", "racer_class": "pro", "driving_experience": 10},
    {"username": "anna_speed", "first_name": "Анна", "last_name": "Сидорова", "racer_class": "am", "driving_experience": 5},
    {"username": "ivan_drift", "first_name": "Иван", "last_name": "Иванов", "racer_class": "junior", "driving_experience": 2},
    {"username": "max_power", "first_name": "Максим", "last_name": "Мощный", "racer_class": "pro", "driving_experience": 12},
    {"username": "alex_drive", "first_name": "Алексей", "last_name": "Водичкин", "racer_class": "am", "driving_experience": 4},
    {"username": "olga_fast", "first_name": "Ольга", "last_name": "Быстрая", "racer_class": "junior", "driving_experience": 1},
]
created_users = []
for u_data in users_data:
    user, created = User.objects.get_or_create(**u_data)
    created_users.append(user)

autos_data = [
    {"state": "А111АА", "make": "Toyota", "model": "Supra", "color": "Красный", "owner": created_users[0]},
    {"state": "Б222ББ", "make": "Nissan", "model": "Skyline", "color": "Синий", "owner": created_users[1]},
    {"state": "В333ВВ", "make": "Toyota", "model": "AE86", "color": "Белый", "owner": created_users[2]},
    {"state": "Г444ГГ", "make": "BMW", "model": "M3", "color": "Красный", "owner": created_users[0]},
    {"state": "Д555ДД", "make": "Mazda", "model": "RX-7", "color": "Черный", "owner": created_users[4]},
    {"state": "Е666ЕЕ", "make": "Toyota", "model": "Camry", "color": "Серый", "owner": created_users[0]},
]
for a_data in autos_data:
    Auto.objects.get_or_create(**a_data)

print("Данные созданы!")

# запросы
print("\nЗапросы:")

toyotas = Auto.objects.filter(make="Toyota")
print("1. Машины Toyota:")
for t in toyotas: print("   -", t)

alexs = User.objects.filter(first_name="Алексей")
print("2. Водители с именем Алексей:")
for a in alexs: print("   -", a)

random_user = User.objects.first()
if random_user:
    print("3. Получение регистраций на гонки случайного владельца:")
    print(f"   Владелец: {random_user.username}, ID: {random_user.id}")
    registrations = Registration.objects.filter(user_id=random_user.id)
    print("   Регистрации на гонки:")
    for r in registrations: print("   -", r)

red_car_owners = User.objects.filter(autos__color__in=("Красный", "Red")).distinct()
print("4. Водители красных машин:")
for owner in red_car_owners: print("   -", owner.username)

current_year = datetime.now().year
target_year = 2020
experience = current_year - target_year
owner_2020 = User.objects.filter(driving_experience__gte=experience)
print(f"5. Владельцы, чей год владения машиной начинается с {target_year}:")
for o in owner_2020: print("   - ", o.username)

# запросы на агрегацию
print("\nЗапросы на агрегацию")

print("1. Самый большой стаж вождения:")
oldest_reg = User.objects.aggregate(Max("driving_experience"))
print("   -", oldest_reg)

print("2. Самая поздняя дата гонки:")
latest_race = Race.objects.aggregate(Max("date"))
print("   -", latest_race)

print("3. Количество машин для каждого водителя:")
cars_per_user = User.objects.annotate(num_cars=Count("autos"))
for u in cars_per_user:
    print(f"   - {u.username}: {u.num_cars} машин(ы)")

print("4. Количество машин каждой марки:")
cars_per_make = Auto.objects.values("make").annotate(count=Count("id"))
for c in cars_per_make:
    print(f"   - {c['make']}: {c['count']} шт.")

print("5. Автовладельцы, отсортированные по стажу вождения:")
sorted_owners = User.objects.order_by("driving_experience").distinct()
for owner in sorted_owners: print(f"   - {owner.username}, стаж: {owner.driving_experience}")
