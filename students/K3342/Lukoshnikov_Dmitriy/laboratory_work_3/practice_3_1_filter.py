from project_first_app.models import (CarOwner, Car, Ownership, DriverLicense)

print('\n1. Автомобили марки Toyota:')

cars = Car.objects.filter(brand='Toyota')

for car in cars:
    print(car)


print('\n2. Водители с именем Олег:')

owners = CarOwner.objects.filter(first_name='Олег')

for owner in owners:
    print(owner)

print('\n3. Водительское удостоверение владельца:')

owner = CarOwner.objects.filter(licenses__isnull=False).distinct().order_by('?').first()

owner_id = owner.id

license = DriverLicense.objects.get(owner_id=owner_id)

print('ID владельца:', owner_id)
print('Владелец:', owner)
print('Удостоверение:', license)

print('\n4. Владельцы красных автомобилей:')

owners = CarOwner.objects.filter(cars__color='Красный').distinct()

for owner in owners:
    print(owner)

print('\n5. Владельцы автомобилей с 2010 года:')

owners = CarOwner.objects.filter(ownerships__start_date__year=2010).distinct()

for owner in owners:
    print(owner)
