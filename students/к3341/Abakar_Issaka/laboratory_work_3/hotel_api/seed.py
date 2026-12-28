"""Заполнение базы тестовыми данными для гостиницы (можно запускать повторно)."""
import os
from datetime import date
from decimal import Decimal

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from hotel.models import (CleaningSchedule, Client, Employee, Floor, Room,
                          RoomType, Stay)

# Этажи
floors = {n: Floor.objects.get_or_create(number=n)[0] for n in (1, 2, 3)}

# Типы номеров (3 типа, цена за сутки)
single = RoomType.objects.get_or_create(
    name='single', defaults={'places': 1, 'price_per_day': Decimal('2500')})[0]
double = RoomType.objects.get_or_create(
    name='double', defaults={'places': 2, 'price_per_day': Decimal('4000')})[0]
triple = RoomType.objects.get_or_create(
    name='triple', defaults={'places': 3, 'price_per_day': Decimal('5500')})[0]

# Номера: (номер, телефон, этаж, тип)
rooms_data = [
    ('101', '100-101', 1, single), ('102', '100-102', 1, double),
    ('103', '100-103', 1, triple), ('201', '100-201', 2, single),
    ('202', '100-202', 2, double), ('203', '100-203', 2, triple),
    ('301', '100-301', 3, double), ('302', '100-302', 3, triple),
]
rooms = {}
for number, phone, fl, rtype in rooms_data:
    rooms[number] = Room.objects.get_or_create(
        number=number,
        defaults={'phone': phone, 'floor': floors[fl], 'room_type': rtype})[0]

# Клиенты: (паспорт, фамилия, имя, отчество, город)
clients_data = [
    ('4501 111111', 'Иванов', 'Иван', 'Иванович', 'Москва'),
    ('4502 222222', 'Петрова', 'Анна', 'Сергеевна', 'Санкт-Петербург'),
    ('4503 333333', 'Сидоров', 'Олег', 'Петрович', 'Москва'),
    ('4504 444444', 'Козлова', 'Мария', 'Андреевна', 'Казань'),
    ('4505 555555', 'Смирнов', 'Павел', 'Игоревич', 'Новосибирск'),
    ('4506 666666', 'Фёдорова', 'Елена', 'Викторовна', 'Москва'),
    ('4507 777777', 'Морозов', 'Артём', 'Денисович', 'Казань'),
    ('4508 888888', 'Волкова', 'Ольга', 'Николаевна', 'Екатеринбург'),
]
clients = []
for passport, ln, fn, pn, city in clients_data:
    clients.append(Client.objects.get_or_create(
        passport_number=passport,
        defaults={'last_name': ln, 'first_name': fn, 'patronymic': pn, 'city': city})[0])
c1, c2, c3, c4, c5, c6, c7, c8 = clients

# Проживания: (клиент, номер, заселение, выселение; None = ещё живёт)
stays_data = [
    (c1, '101', date(2026, 7, 5), date(2026, 7, 12)),
    (c2, '102', date(2026, 7, 10), date(2026, 7, 20)),
    (c3, '102', date(2026, 7, 15), date(2026, 7, 25)),
    (c4, '103', date(2026, 8, 1), date(2026, 8, 10)),
    (c5, '201', date(2026, 9, 20), date(2026, 10, 5)),
    (c6, '202', date(2026, 10, 1), date(2026, 10, 10)),
    (c1, '103', date(2026, 10, 12), date(2026, 10, 18)),
    (c7, '203', date(2026, 10, 15), date(2026, 10, 25)),
    (c8, '301', date(2026, 11, 2), date(2026, 11, 9)),
    (c2, '302', date(2026, 12, 1), None),
    (c4, '101', date(2026, 12, 10), None),
]
for client, room_number, cin, cout in stays_data:
    Stay.objects.get_or_create(
        client=client, room=rooms[room_number], check_in=cin,
        defaults={'check_out': cout})

# Сотрудники
emp_data = [
    ('Орлов', 'Дмитрий', 'Алексеевич', date(2025, 1, 10)),
    ('Лебедева', 'Наталья', 'Павловна', date(2025, 3, 1)),
    ('Зайцев', 'Роман', 'Юрьевич', date(2025, 6, 15)),
]
emps = [Employee.objects.get_or_create(
    last_name=ln, first_name=fn, patronymic=pn, defaults={'hired_at': h})[0]
    for ln, fn, pn, h in emp_data]
e1, e2, e3 = emps

# График уборки: (сотрудник, день недели 0=пн..6=вс, этаж)
schedule_data = [
    (e1, 0, 1), (e1, 2, 2), (e1, 4, 3),
    (e2, 1, 1), (e2, 3, 2), (e2, 5, 3),
    (e3, 6, 1),
]
for emp, wd, fl in schedule_data:
    CleaningSchedule.objects.get_or_create(
        employee=emp, weekday=wd, defaults={'floor': floors[fl]})

print('Этажей:', Floor.objects.count())
print('Типов номеров:', RoomType.objects.count())
print('Номеров:', Room.objects.count())
print('Клиентов:', Client.objects.count())
print('Проживаний:', Stay.objects.count())
print('Сотрудников:', Employee.objects.count())
print('Записей графика:', CleaningSchedule.objects.count())