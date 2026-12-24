# Запуск: Get-Content .\seed_3_1.py -Raw | python manage.py shell 
# Перед запуском: python3 manage.py migrate


from datetime import date

from project_first_app.models import User, Car, DriverLicense, DriverCar

cars = [
    Car.objects.create(number="А123ВС777", brand="Toyota",  model="Camry",   color="белый"),
    Car.objects.create(number="К456ОР178", brand="Toyota",  model="Corolla", color="красный"),
    Car.objects.create(number="М789УК52",  brand="Lada",    model="Vesta",   color="красный"),
    Car.objects.create(number="О111ТТ99",  brand="BMW",     model="X5",      color="чёрный"),
    Car.objects.create(number="С222НН77",  brand="Kia",     model="Rio",     color="синий"),
    Car.objects.create(number="Т333ММ50",  brand="Hyundai", model="Solaris", color="белый"),
]

owners_data = [
    ("oleg1",   "Олег",    "Смирнов",   date(2008, 3, 14)),  
    ("oleg2",   "Олег",    "Кузнецов",  date(2015, 7, 2)),   
    ("nikolay", "Николай", "Иванов",    date(2010, 1, 25)),
    ("dmitry",  "Дмитрий", "Петров",    date(2019, 11, 30)),
    ("ivan",    "Иван",    "Сидоров",   date(2012, 6, 18)),
    ("sergey",  "Сергей",  "Соколов",   date(2016, 9, 5)),
    ("alexey",  "Алексей", "Волков",    date(2013, 12, 1)),
]

owners = []
for i, (username, first, last, lic_date) in enumerate(owners_data):
    owner = User.objects.create(
        username=username,
        first_name=first,
        last_name=last,
        email=f"{username}@example.com",
        birth_date=date(1985 + i, (i % 12) + 1, (i % 27) + 1),
        passport_number=f"{4000 + i} {500000 + i}",
        home_address=f"ул. Ленина, д. {i + 1}",
        nationality="Российская Федерация",
    )
    lic = DriverLicense.objects.create(driver=owner, number=f"77{1000000 + i}", type="B")
    lic.received_at = lic_date   
    lic.save()                   
    owners.append(owner)

ownership = [
    (owners[0], cars[0], date(2010, 5, 10), date(2018, 4, 1)),
    (owners[0], cars[1], date(2019, 2, 14), date(2025, 6, 30)),
    (owners[1], cars[1], date(2010, 8, 22), date(2024, 12, 31)),
    (owners[2], cars[2], date(2011, 3, 3),  date(2021, 3, 3)),
    (owners[3], cars[0], date(2013, 7, 19), date(2020, 10, 5)),
    (owners[3], cars[3], date(2020, 10, 6), date(2025, 1, 15)),
    (owners[4], cars[4], date(2012, 1, 30), date(2017, 9, 12)),
    (owners[5], cars[5], date(2016, 4, 4),  date(2022, 8, 8)),
    (owners[5], cars[2], date(2010, 11, 11), date(2015, 5, 5)),
    (owners[6], cars[3], date(2014, 6, 6),  date(2023, 2, 2)),
    (owners[6], cars[4], date(2023, 3, 1),  date(2025, 12, 31)),
    (owners[1], cars[5], date(2017, 9, 9),  date(2019, 1, 1)),
]
for owner, car, started, ended in ownership:
    DriverCar.objects.create(driver=owner, car=car, started_at=started, ended_at=ended)
