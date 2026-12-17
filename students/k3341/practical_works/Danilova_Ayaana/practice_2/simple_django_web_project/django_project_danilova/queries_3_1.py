# Запуск: Get-Content .\queries_3_1.py -Raw | python manage.py shell


from django.db.models import Min, Max, Count
from project_first_app.models import User, Car, DriverLicense, DriverCar

print("=" * 78)
print("ЗАДАНИЕ 2 — фильтрация")
print("=" * 78)

print("\n1. Машины марки Toyota:")
for car in Car.objects.filter(brand="Toyota"):
    print(f"   {car.number} — {car.brand} {car.model} ({car.color})")

print("\n2. Водители по имени Олег:")
for u in User.objects.filter(first_name="Олег"):
    print(f"   [{u.id}] {u.get_full_name()} ({u.username})")

print("\n3. Случайный владелец и его удостоверение:")
owner = User.objects.order_by("?").first()           # запрос 1 — случайная строка
license_ = DriverLicense.objects.get(driver_id=owner.id)  # запрос 2 — по внешнему ключу
print(f"   id владельца = {owner.id} ({owner.get_full_name()})")
print(f"   ВУ: {license_.number}, тип {license_.type}, выдано {license_.received_at}")

print("\n4. Владельцы красных машин:")
for u in User.objects.filter(cars__color="красный").distinct():
    print(f"   [{u.id}] {u.get_full_name()}")

print("\n5. Владельцы с годом начала владения 2010:")
for u in User.objects.filter(drivercar__started_at__year=2010).distinct():
    print(f"   [{u.id}] {u.get_full_name()}")

print("\n" + "=" * 78)
print("ЗАДАНИЕ 3 — агрегация, аннотация, группировка, сортировка")
print("=" * 78)

oldest = DriverLicense.objects.aggregate(Min("received_at"))
print(f"\n1. Самое старое ВУ выдано: {oldest['received_at__min']}")

latest = (
    DriverCar.objects
    .filter(car__model__in=Car.objects.values_list("model", flat=True))
    .aggregate(latest=Max("ended_at"))
)
print(f"2. Самая поздняя дата владения: {latest['latest']}")

print("\n3. Количество машин у каждого водителя:")
rows = (
    User.objects
    .annotate(car_count=Count("cars"))     
    .values("username", "car_count")
    .order_by("username")
)
for row in rows:
    print(f"   {row['username']:<10} — {row['car_count']}")

print("\n4. Количество машин по маркам:")
rows = (
    Car.objects
    .values("brand")
    .annotate(count=Count("id"))
    .order_by("brand")
)
for row in rows:
    print(f"   {row['brand']:<10} — {row['count']}")

print("\n5. Владельцы, отсортированные по дате выдачи ВУ:")
for u in User.objects.order_by("licenses__received_at").distinct():
    lic = u.licenses.first()
    print(f"   {u.get_full_name():<20} ВУ от {lic.received_at}")

print("\nSQL запроса 3.5:")
print(User.objects.order_by("licenses__received_at").distinct().query)