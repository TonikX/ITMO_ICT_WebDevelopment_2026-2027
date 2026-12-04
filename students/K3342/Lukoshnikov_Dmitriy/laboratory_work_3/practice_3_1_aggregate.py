from django.db.models import Min, Max, Count
from project_first_app.models import CarOwner, Car, Ownership, DriverLicense

print('\n1. Дата выдачи самого старого удостоверения:')
print(DriverLicense.objects.aggregate(oldest=Min('issue_date')))

print('\n2. Самая поздняя дата начала владения Toyota Camry:')
print(Ownership.objects.filter(car__brand='Toyota', car__model_name='Camry').aggregate(latest=Max('start_date')))

print('\n3. Количество машин у каждого владельца:')
owners = CarOwner.objects.annotate(car_count=Count('cars', distinct=True))

for owner in owners:
    print(owner, owner.car_count)

print('\n4. Количество машин каждой марки:')
cars = Car.objects.values('brand').annotate(count=Count('id')).order_by('brand')

for car in cars:
    print(car['brand'], car['count'])

print('\n5. Владельцы по дате выдачи удостоверения:')
owners = CarOwner.objects.annotate(license_date=Min('licenses__issue_date')).order_by('license_date').distinct()

for owner in owners:
    print(owner, owner.license_date)
