import os
import django
import datetime

# 1. Настраиваем окружение Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_project_Ostanin.settings')
django.setup()

from django.utils import timezone
from project_first_app.models import User, DriverLicense, Car, Ownership


# 2. Очищаем старые данные (сначала Ownership, т.к. он ссылается на User и Car)
Ownership.objects.all().delete()
DriverLicense.objects.all().delete()
Car.objects.all().delete()
# Удаляем только тех пользователей, которые не являются суперпользователями
User.objects.filter(is_superuser=False).delete()
print('Старые данные очищены.\n')


# 3. Создаём 7 автовладельцев (пользователей)
#    У AbstractUser обязательные поля: username. Опциональные: first_name, last_name, email.
owners_data = [
    ('ivanov',   'Иван',    'Иванов'),
    ('petrov',   'Пётр',    'Петров'),
    ('sidorov',  'Сергей',  'Сидоров'),
    ('olegov',   'Олег',    'Олегов'),
    ('smirnov',  'Алексей', 'Смирнов'),
    ('kuznetsov','Дмитрий', 'Кузнецов'),
    ('popov',    'Андрей',  'Попов'),
]

owners = []
for username, first, last in owners_data:
    owner = User.objects.create_user(
        username=username,
        first_name=first,
        last_name=last,
        password='testpass123',  # тестовый пароль
    )
    owners.append(owner)
    print(f'Создан владелец: {owner} (id={owner.id})')


# 4. Создаём 6 автомобилей
cars_data = [
    ('А123БВ77',  'Toyota',  'Camry',   'красный'),
    ('Е456КХ199', 'Toyota',  'Corolla', 'синий'),
    ('О789РТ50',  'BMW',     'X5',      'чёрный'),
    ('С012УФ77',  'Lada',    'Vesta',   'белый'),
    ('Т345ЦЧ97',  'Kia',     'Rio',     'красный'),
    ('У678ШЩ90',  'Hyundai', 'Solaris', 'серебристый'),
]

cars = []
for plate, mark, model, color in cars_data:
    car = Car.objects.create(
        license_plate=plate,
        mark=mark,
        model=model,
        color=color,
    )
    cars.append(car)
    print(f'Создан автомобиль: {car} (id={car.id})')


# 5. Каждому владельцу — водительское удостоверение
license_types = ['B', 'B', 'C', 'B', 'B', 'BE', 'B']
for i, owner in enumerate(owners):
    DriverLicense.objects.create(
        car_owner=owner,  # поле называется car_owner, ссылается на User
        number=f'{1000 + i} AB',
        type=license_types[i],
        date_release=timezone.make_aware(datetime.datetime(2010 + i, 5, 15)),
    )
print(f'\nСоздано удостоверений: {DriverLicense.objects.count()}')


# 6. Привязываем автомобили к владельцам через ассоциативную таблицу Ownership
#    (каждому владельцу от 1 до 3 машин, как требует задание)
ownership_map = {
    owners[0]: [cars[0], cars[1]],          # 2 машины
    owners[1]: [cars[2]],                   # 1 машина
    owners[2]: [cars[3], cars[4], cars[5]], # 3 машины
    owners[3]: [cars[0]],                   # 1 машина
    owners[4]: [cars[1], cars[2]],          # 2 машины
    owners[5]: [cars[3]],                   # 1 машина
    owners[6]: [cars[4], cars[5]],          # 2 машины
}

for owner, owner_cars in ownership_map.items():
    for car in owner_cars:
        Ownership.objects.create(
            owner=owner,   # поле называется owner (не car_owner!)
            car=car,
            date_start=timezone.make_aware(datetime.datetime(2015, 1, 1)),
            date_end=timezone.make_aware(datetime.datetime(2022, 12, 31)),
        )


# 7. Итоговая статистика и вывод созданных объектов
print('\n========== ИТОГИ ==========')
print(f'Автовладельцев : {User.objects.filter(is_superuser=False).count()}')
print(f'Автомобилей    : {Car.objects.count()}')
print(f'Удостоверений  : {DriverLicense.objects.count()}')
print(f'Записей владения: {Ownership.objects.count()}')

print('\n--- Все владельцы и их машины ---')
for owner in User.objects.filter(is_superuser=False):
    owned_cars = Car.objects.filter(ownership__owner=owner)
    lic = DriverLicense.objects.filter(car_owner=owner).first()
    cars_str = ', '.join(str(c) for c in owned_cars) if owned_cars.exists() else 'нет машин'
    lic_str = f'удост. №{lic.number}, {lic.date_release.year}' if lic else 'без удостоверения'
    print(f'{owner} ({lic_str}): {cars_str}')