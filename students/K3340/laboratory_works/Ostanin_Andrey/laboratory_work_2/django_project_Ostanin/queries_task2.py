import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_project_Ostanin.settings')
django.setup()

from project_first_app.models import User, DriverLicense, Car, Ownership

print("="*60)
print("1. Выведите все машины марки «Toyota»")
print("="*60)
toyota_cars = Car.objects.filter(mark='Toyota')
for car in toyota_cars:
    print(f"- {car}")

print("\n" + "="*60)
print("2. Найдите всех водителей с именем «Олег»")
print("="*60)
oleg_drivers = User.objects.filter(first_name='Олег')
for driver in oleg_drivers:
    print(f"- {driver}")

print("\n" + "="*60)
print("3. Возьмите любого владельца, получите его id, и по этому id получите экземпляр удостоверения (в 2 запроса)")
print("="*60)
# Берем первого попавшегося не-суперпользователя
random_owner = User.objects.filter(is_superuser=False).first()
print(f"Выбранный владелец: {random_owner}")
print(f"Его ID: {random_owner.id}")

# Второй запрос: ищем удостоверение по car_owner_id
license_obj = DriverLicense.objects.get(car_owner_id=random_owner.id)
print(f"Найдено удостоверение: №{license_obj.number}, тип: {license_obj.type}, выдано: {license_obj.date_release.year}")

print("\n" + "="*60)
print("4. Выведите всех владельцев красных машин")
print("="*60)
# Используем related_name 'ownerships', который мы добавили. 
# distinct() нужен, чтобы один владелец не выводился дважды, если у него несколько красных машин.
red_car_owners = User.objects.filter(ownerships__car__color='красный').distinct()
for owner in red_car_owners:
    print(f"- {owner}")

print("\n" + "="*60)
print("5. Найдите всех владельцев, чей год владения машиной начинается с 2015")
print("="*60)
# В seed.py мы ставили date_start = 2015-01-01, поэтому ищем 2015 год.
owners_2015 = User.objects.filter(ownerships__date_start__year=2015).distinct()
for owner in owners_2015:
    print(f"- {owner}")