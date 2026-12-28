import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_project_abakar.settings')
django.setup()

from datetime import date
from project_first_app.models import CarOwner, Car, Ownership, DriverLicense

# --- 1. Автовладельцы (7 новых) -------------------------------------------
owners_data = [
    # username, имя, фамилия, дата рождения, паспорт, адрес, национальность
    ('oleg_i', 'Олег', 'Иванов', date(1985, 3, 12), '4510 111111', 'Москва, ул. Ленина, 1', 'Россия'),
    ('anna_p', 'Анна', 'Петрова', date(1990, 7, 25), '4511 222222', 'Санкт-Петербург, Невский пр., 10', 'Россия'),
    ('sergey_s', 'Сергей', 'Смирнов', date(1978, 11, 3), '4512 333333', 'Казань, ул. Баумана, 5', 'Россия'),
    ('olga_k', 'Ольга', 'Кузнецова', date(1988, 1, 17), '4513 444444', 'Москва, ул. Тверская, 7', 'Россия'),
    ('oleg_v', 'Олег', 'Волков', date(1982, 5, 30), '4514 555555', 'Сочи, ул. Морская, 3', 'Россия'),
    ('maria_n', 'Мария', 'Николаева', date(1995, 9, 9), '4515 666666', 'Тверь, ул. Советская, 12', 'Россия'),
    ('dmitry_f', 'Дмитрий', 'Фёдоров', date(1975, 12, 1), '4516 777777', 'Омск, ул. Мира, 20', 'Россия'),
]
owners = {}
for username, first, last, birth, passport, address, nation in owners_data:
    owner, created = CarOwner.objects.get_or_create(
        username=username,
        defaults=dict(first_name=first, last_name=last, birth_date=birth,
                      passport_number=passport, home_address=address,
                      nationality=nation))
    if created:
        owner.set_password('pass12345')
        owner.save()
    owners[username] = owner

# --- 2. Автомобили (6 новых) ----------------------------------------------
cars_data = [
    ('A111AA77', 'Toyota', 'Camry', 'красный'),
    ('B222BB78', 'Toyota', 'Corolla', 'белый'),
    ('C333CC99', 'BMW', 'X5', 'чёрный'),
    ('D444DD50', 'Lada', 'Vesta', 'красный'),
    ('E555EE77', 'Kia', 'Rio', 'синий'),
    ('F666FF78', 'Ford', 'Focus', 'белый'),
]
cars = {}
for number, brand, model, color in cars_data:
    car, _ = Car.objects.get_or_create(
        state_number=number,
        defaults=dict(brand=brand, model_name=model, color=color))
    cars[number] = car

# --- 3. Водительские удостоверения (по одному каждому) --------------------
licenses_data = [
    ('oleg_i', '7701123456', 'B', date(2005, 4, 10)),
    ('anna_p', '7802234567', 'B', date(2012, 8, 1)),
    ('sergey_s', '1603345678', 'B,C', date(1999, 6, 15)),
    ('olga_k', '7704456789', 'B', date(2009, 2, 20)),
    ('oleg_v', '2305567890', 'B', date(2003, 10, 5)),
    ('maria_n', '6906678901', 'B', date(2016, 3, 3)),
    ('dmitry_f', '5507789012', 'B,C,D', date(1996, 1, 25)),
]
for username, number, ltype, issued in licenses_data:
    DriverLicense.objects.get_or_create(
        owner=owners[username], license_number=number,
        defaults=dict(license_type=ltype, issue_date=issued))

# --- 4. Владение: каждому от 1 до 3 автомобилей ---------------------------
# (владелец, номер авто, начало, конец)
ownerships_data = [
    ('oleg_i', 'A111AA77', date(2010, 3, 1), date(2015, 6, 30)),
    ('oleg_i', 'C333CC99', date(2016, 1, 10), None),
    ('anna_p', 'B222BB78', date(2011, 5, 20), date(2018, 5, 19)),
    ('anna_p', 'D444DD50', date(2019, 1, 1), None),
    ('sergey_s', 'A111AA77', date(2015, 7, 1), date(2020, 12, 31)),
    ('sergey_s', 'E555EE77', date(2021, 2, 1), None),
    ('sergey_s', 'F666FF78', date(2012, 4, 4), date(2017, 4, 3)),
    ('olga_k', 'D444DD50', date(2012, 9, 1), date(2018, 12, 31)),
    ('olga_k', 'E555EE77', date(2014, 1, 1), date(2020, 12, 31)),
    ('oleg_v', 'C333CC99', date(2010, 7, 7), date(2015, 12, 31)),
    ('maria_n', 'B222BB78', date(2018, 5, 20), None),
    ('maria_n', 'F666FF78', date(2017, 4, 4), None),
    ('maria_n', 'A111AA77', date(2021, 1, 1), None),
    ('dmitry_f', 'F666FF78', date(2010, 1, 1), date(2012, 4, 3)),
]
for username, number, start, end in ownerships_data:
    Ownership.objects.get_or_create(
        owner=owners[username], car=cars[number], start_date=start,
        defaults=dict(end_date=end))

# --- 5. Вывод созданных объектов ------------------------------------------
print('=== Автовладельцы, удостоверения и автомобили ===')
for username in owners:
    o = owners[username]
    lic = o.licenses.first()
    print(f'{o} | удостоверение: {lic.license_number} ({lic.license_type}), выдано {lic.issue_date}')
    for own in o.ownerships.select_related('car'):
        print(f'    {own.car}  {own.start_date} — {own.end_date or "по н.в."}')
print()
print('Всего владельцев:', CarOwner.objects.count())
print('Всего автомобилей:', Car.objects.count())
print('Всего удостоверений:', DriverLicense.objects.count())
print('Всего записей владения:', Ownership.objects.count())