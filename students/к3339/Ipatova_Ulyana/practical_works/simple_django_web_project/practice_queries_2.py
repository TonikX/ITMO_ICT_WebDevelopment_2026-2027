from project_first_app.models import Car, DriverLicense, Owner, Ownership

print('ЗАПРОС 1. Автомобили выбранной марки')
brand = 'Toyota'
print('Марка:', brand)
brand_cars = Car.objects.filter(brand=brand)
for car in brand_cars:
    print(
        f'ID: {car.id}; номер: {car.plate_number}; '
        f'марка: {car.brand}; модель: {car.model}; цвет: {car.color}'
    )
print('Количество автомобилей:', brand_cars.count())

print('\nЗАПРОС 2. Водители с выбранным именем')
first_name = 'Анна'
print('Имя:', first_name)
drivers_with_name = Owner.objects.filter(
    user__first_name=first_name,
    driver_licenses__isnull=False,
).distinct()
for owner in drivers_with_name:
    print(
        f'ID: {owner.id}; имя: {owner.user.first_name}; '
        f'фамилия: {owner.user.last_name}'
    )
print('Количество водителей:', drivers_with_name.count())

print('\nЗАПРОС 3. Получение водительского удостоверения по ID владельца')
practice_usernames = [
    'orm_practice_01', 'orm_practice_02', 'orm_practice_03',
    'orm_practice_04', 'orm_practice_05', 'orm_practice_06', 'orm_practice_07',
]
practice_owners = Owner.objects.filter(user__username__in=practice_usernames)

selected_owner = practice_owners.order_by('?').first()
if selected_owner is None:
    print('Владельцы из предыдущей практики не найдены.')
else:
    owner_id = selected_owner.id
    print('Выбранный владелец:', selected_owner)
    print('Логин:', selected_owner.user.username)
    print('ID владельца:', owner_id)
    driver_license = DriverLicense.objects.get(owner_id=owner_id)
    print('Объект удостоверения:', driver_license)
    print('Тип полученного объекта:', type(driver_license))
    print('ID удостоверения:', driver_license.id)
    print('Номер удостоверения:', driver_license.license_number)
    print('Тип удостоверения:', driver_license.license_type)
    print('Дата выдачи:', driver_license.issue_date)
    print('Владелец удостоверения:', selected_owner)

print('\nЗАПРОС 4. Владельцы автомобилей выбранного цвета')
color = 'Red'
print('Цвет:', color)
color_owners = Owner.objects.filter(cars__color=color).distinct()
for owner in color_owners:
    print(
        f'ID: {owner.id}; имя: {owner.user.first_name}; '
        f'фамилия: {owner.user.last_name}'
    )
    owner_color_cars = owner.cars.filter(color=color)
    for car in owner_color_cars:
        print(f'  {car.plate_number}: {car.brand} {car.model}, цвет: {car.color}')
print('Количество владельцев:', color_owners.count())

print('\nЗАПРОС 5. Владельцы по году начала владения автомобилем')
ownership_year = 2010
print('Год начала владения:', ownership_year)
owners_by_year = Owner.objects.filter(
    ownerships__start_date__year=ownership_year,
).distinct()
for owner in owners_by_year:
    print(
        f'ID: {owner.id}; имя: {owner.user.first_name}; '
        f'фамилия: {owner.user.last_name}'
    )
    owner_periods = Ownership.objects.filter(
        owner=owner,
        start_date__year=ownership_year,
    )
    for ownership in owner_periods:
        if ownership.end_date is None:
            end_date_text = 'продолжается'
        else:
            end_date_text = ownership.end_date
        print(
            f'  Автомобиль: {ownership.car}; '
            f'начало: {ownership.start_date}; окончание: {end_date_text}'
        )
print('Количество владельцев:', owners_by_year.count())
