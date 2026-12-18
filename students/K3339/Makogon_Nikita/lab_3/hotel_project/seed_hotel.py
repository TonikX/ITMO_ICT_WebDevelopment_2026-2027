from datetime import date
from decimal import Decimal
from hotel.models import RoomType, Floor, Room, Client, Stay, Staff, CleaningSchedule

CleaningSchedule.objects.all().delete()
Stay.objects.all().delete()
Room.objects.all().delete()
RoomType.objects.all().delete()
Floor.objects.all().delete()
Client.objects.all().delete()
Staff.objects.all().delete()

# Типы номеров
rt_single = RoomType.objects.create(name="Одноместный", capacity=1, price_per_day=Decimal("3500.00"))
rt_double = RoomType.objects.create(name="Двухместный", capacity=2, price_per_day=Decimal("5500.00"))
rt_triple = RoomType.objects.create(name="Трёхместный", capacity=3, price_per_day=Decimal("7500.00"))

# Этажи
f1 = Floor.objects.create(number=1)
f2 = Floor.objects.create(number=2)
f3 = Floor.objects.create(number=3)

# Номера
r101 = Room.objects.create(room_number="101", phone="1001", floor=f1, room_type=rt_single)
r102 = Room.objects.create(room_number="102", phone="1002", floor=f1, room_type=rt_double)
r201 = Room.objects.create(room_number="201", phone="2001", floor=f2, room_type=rt_double)
r202 = Room.objects.create(room_number="202", phone="2002", floor=f2, room_type=rt_triple)
r301 = Room.objects.create(room_number="301", phone="3001", floor=f3, room_type=rt_single)
r302 = Room.objects.create(room_number="302", phone="3002", floor=f3, room_type=rt_triple)

# Клиенты (residence — место жительства)
c1 = Client.objects.create(passport_number="4010 100001", last_name="Иванов", first_name="Сергей", patronymic="Петрович", residence="Москва")
c2 = Client.objects.create(passport_number="4011 200002", last_name="Смирнова", first_name="Ольга", patronymic="Андреевна", residence="Москва")
c3 = Client.objects.create(passport_number="4012 300003", last_name="Кузнецов", first_name="Артём", patronymic="Игоревич", residence="Казань")
c4 = Client.objects.create(passport_number="4013 400004", last_name="Попова", first_name="Мария", patronymic="Сергеевна", residence="Новосибирск")
c5 = Client.objects.create(passport_number="4014 500005", last_name="Волков", first_name="Дмитрий", patronymic="Олегович", residence="Екатеринбург")

# Проживания (arrival_city — город прибытия в конкретную поездку)
Stay.objects.create(client=c1, room=r101, arrival_city="Москва", check_in_date=date(2026, 10, 5), check_out_date=date(2026, 10, 12), price_per_day=rt_single.price_per_day)
Stay.objects.create(client=c2, room=r201, arrival_city="Москва", check_in_date=date(2026, 10, 8), check_out_date=date(2026, 10, 15), price_per_day=rt_double.price_per_day)
Stay.objects.create(client=c3, room=r101, arrival_city="Казань", check_in_date=date(2026, 10, 20), check_out_date=date(2026, 10, 25), price_per_day=rt_single.price_per_day)
Stay.objects.create(client=c4, room=r201, arrival_city="Новосибирск", check_in_date=date(2026, 11, 10), check_out_date=None, price_per_day=rt_double.price_per_day)
Stay.objects.create(client=c5, room=r202, arrival_city="Москва", check_in_date=date(2026, 11, 15), check_out_date=None, price_per_day=rt_triple.price_per_day)
Stay.objects.create(client=c1, room=r202, arrival_city="Сочи", check_in_date=date(2026, 11, 18), check_out_date=None, price_per_day=rt_triple.price_per_day)

# Служащие
s1 = Staff.objects.create(last_name="Морозова", first_name="Елена", patronymic="Викторовна", hire_date=date(2024, 3, 1))
s2 = Staff.objects.create(last_name="Соколова", first_name="Наталья", patronymic="Ивановна", hire_date=date(2025, 1, 15))
s3 = Staff.objects.create(last_name="Лебедева", first_name="Татьяна", patronymic="Алексеевна", hire_date=date(2025, 6, 10))

# Расписание уборки (разные этажи в разные дни недели)
CleaningSchedule.objects.create(staff=s1, floor=f1, day_of_week=1)
CleaningSchedule.objects.create(staff=s1, floor=f2, day_of_week=2)
CleaningSchedule.objects.create(staff=s1, floor=f3, day_of_week=3)

CleaningSchedule.objects.create(staff=s2, floor=f2, day_of_week=1)
CleaningSchedule.objects.create(staff=s2, floor=f3, day_of_week=2)
CleaningSchedule.objects.create(staff=s2, floor=f1, day_of_week=4)

CleaningSchedule.objects.create(staff=s3, floor=f3, day_of_week=1)
CleaningSchedule.objects.create(staff=s3, floor=f1, day_of_week=2)
CleaningSchedule.objects.create(staff=s3, floor=f2, day_of_week=5)

print("Готово! Номеров:", Room.objects.count(), "Клиентов:", Client.objects.count(), "Проживаний:", Stay.objects.count())