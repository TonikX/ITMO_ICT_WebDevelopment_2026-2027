from django.db.models import Min, Max, Count
from project_first_app.models import Car, DriverLicense, Owner, Ownership

print('ЗАПРОС 1. Дата выдачи самого старого водительского удостоверения')
oldest_license = DriverLicense.objects.aggregate(oldest_date=Min('issue_date'))
print('Дата выдачи самого старого удостоверения:', oldest_license['oldest_date'])

print('\nЗАПРОС 2. Самая поздняя дата владения автомобилем выбранной модели')
car_model = 'Corolla'
print('Модель автомобиля:', car_model)
model_ownerships = Ownership.objects.filter(car__model=car_model)
latest_ownership = model_ownerships.aggregate(latest_date=Max('end_date'))
print('Самая поздняя дата окончания владения:', latest_ownership['latest_date'])

print('\nЗАПРОС 3. Количество автомобилей каждого водителя')
drivers = Owner.objects.filter(driver_licenses__isnull=False)
drivers_with_car_count = drivers.annotate(car_count=Count('cars', distinct=True))
for owner in drivers_with_car_count:
    print(
        f'ID: {owner.id}; имя: {owner.user.first_name}; '
        f'фамилия: {owner.user.last_name}; автомобилей: {owner.car_count}'
    )

print('\nЗАПРОС 4. Количество автомобилей каждой марки')
cars_by_brand = Car.objects.values('brand').annotate(car_count=Count('id'))
cars_by_brand = cars_by_brand.order_by('brand')
for brand_info in cars_by_brand:
    print(f'Марка: {brand_info["brand"]}; автомобилей: {brand_info["car_count"]}')

print('\nЗАПРОС 5. Автовладельцы, отсортированные по дате выдачи удостоверения')
owners_with_license_date = Owner.objects.annotate(
    license_date=Min('driver_licenses__issue_date')
)
sorted_owners = owners_with_license_date.order_by('license_date', 'id').distinct()
for owner in sorted_owners:
    if owner.license_date is None:
        license_date_text = 'Удостоверение отсутствует'
    else:
        license_date_text = owner.license_date
    print(
        f'ID: {owner.id}; имя: {owner.user.first_name}; '
        f'фамилия: {owner.user.last_name}; дата выдачи: {license_date_text}'
    )
