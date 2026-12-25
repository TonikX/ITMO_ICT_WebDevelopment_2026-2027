import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_project_Ostanin.settings')
django.setup()

from django.db.models import Min, Max, Count
from project_first_app.models import User, DriverLicense, Car, Ownership

print("="*60)
print("1. Вывод даты выдачи самого старшего водительского удостоверения")
print("="*60)
# Самый старший = самая ранняя дата (Min)
oldest_license = DriverLicense.objects.aggregate(oldest_date=Min('date_release'))
print(f"Самая ранняя дата выдачи: {oldest_license['oldest_date']}")

print("\n" + "="*60)
print("2. Самая поздняя дата владения машиной")
print("="*60)
# Самая поздняя дата = Max
latest_ownership = Ownership.objects.aggregate(latest_date=Max('date_end'))
print(f"Самая поздняя дата окончания владения: {latest_ownership['latest_date']}")

print("\n" + "="*60)
print("3. Выведите количество машин для каждого водителя")
print("="*60)
# Аннотируем каждого пользователя количеством связанных записей в Ownership
drivers_with_cars = User.objects.filter(is_superuser=False).annotate(car_count=Count('ownerships'))
for driver in drivers_with_cars:
    print(f"{driver} — машин: {driver.car_count}")

print("\n" + "="*60)
print("4. Подсчитайте количество машин каждой марки")
print("="*60)
# Группируем через values('mark') и считаем через Count
cars_by_mark = Car.objects.values('mark').annotate(count=Count('id')).order_by('-count')
for item in cars_by_mark:
    print(f"Марка: {item['mark']}, количество: {item['count']}")

print("\n" + "="*60)
print("5. Отсортируйте всех автовладельцев по дате выдачи удостоверения")
print("="*60)
# Сортируем по дате через связь licenses, используем distinct() чтобы убрать дубли
sorted_owners = User.objects.filter(is_superuser=False).order_by('licenses__date_release').distinct()
for owner in sorted_owners:
    # Находим дату выдачи для красивого вывода
    lic_date = owner.licenses.first().date_release.date() if owner.licenses.exists() else 'нет'
    print(f"{owner} — дата выдачи удостоверения: {lic_date}")