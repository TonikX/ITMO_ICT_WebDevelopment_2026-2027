import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_project_abakar.settings')
django.setup()

from django.db.models import Count, Max, Min
from project_first_app.models import CarOwner, Car, Ownership, DriverLicense


def title(text):
    print()
    print('=' * 70)
    print(text)
    print('=' * 70)


# ======================= ЗАДАНИЕ 2. Фильтрация ============================

title('2.1 Все машины марки Toyota: Car.objects.filter(brand="Toyota")')
for car in Car.objects.filter(brand='Toyota'):
    print(car)

title('2.2 Все водители с именем «Олег»: CarOwner.objects.filter(first_name="Олег")')
for owner in CarOwner.objects.filter(first_name='Олег'):
    print(owner, '| id =', owner.id)

title('2.3 Случайный владелец -> его id -> удостоверение (2 запроса)')
owner = CarOwner.objects.filter(licenses__isnull=False).order_by('?').first()
print('Владелец:', owner, '| id =', owner.id)
lic = DriverLicense.objects.get(owner_id=owner.id)
print('Удостоверение:', lic.license_number, lic.license_type, lic.issue_date)

title('2.4 Владельцы красных машин: CarOwner.objects.filter(car__color="красный").distinct()')
for owner in CarOwner.objects.filter(car__color='красный').distinct():
    print(owner)

title('2.5 Владельцы, чей год владения начинается с 2010: ownerships__start_date__year=2010')
for owner in CarOwner.objects.filter(ownerships__start_date__year=2010).distinct():
    print(owner)

# ======================= ЗАДАНИЕ 3. Агрегация =============================

title('3.1 Дата выдачи самого старшего удостоверения: aggregate(Min("issue_date"))')
print(DriverLicense.objects.aggregate(oldest=Min('issue_date')))

title('3.2 Самая поздняя дата начала владения машиной модели Camry: aggregate(Max("start_date"))')
print(Ownership.objects.filter(car__model_name='Camry').aggregate(latest=Max('start_date')))

title('3.3 Количество машин у каждого водителя: annotate(Count("car", distinct=True))')
for owner in CarOwner.objects.annotate(cars_count=Count('car', distinct=True)):
    print(owner, owner.cars_count)

title('3.4 Количество машин каждой марки: values("brand").annotate(Count("id"))')
for row in Car.objects.values('brand').annotate(cnt=Count('id')).order_by('brand'):
    print(row)

title('3.5 Владельцы по дате выдачи удостоверения: order_by("licenses__issue_date").distinct()')
for owner in CarOwner.objects.filter(licenses__isnull=False).order_by('licenses__issue_date').distinct():
    print(owner, owner.licenses.first().issue_date)