# Практика 3.1. Запросы Django ORM

В приложении `cars` используется модель автовладельцев из практики 2.1.

## Модель

| Модель | Поля и связи |
| --- | --- |
| CarOwner | Имя, фамилия, дата рождения; `cars` — M:N через Ownership |
| Car | Госномер, марка, модель, цвет; обратная связь `owners` |
| DrivingLicense | Номер, категория, дата выдачи; OneToOne на владельца, `related_name="license"` |
| Ownership | Владелец, автомобиль, начало и окончание владения; обратная связь `ownerships` |

## Задание 1. Создание объектов

Команда `python manage.py practice31` создаёт 7 владельцев, 6 машин, 7 удостоверений и 13 записей владения. Владельцам назначается соответственно 1, 2, 3, 1, 2, 3 и 1 автомобиль. Разные владельцы владеют общей машиной в разные годы, без пересечения полуинтервалов.

Основной код находится в `cars/management/commands/practice31.py`:

```python
owner, _ = CarOwner.objects.get_or_create(
    first_name=name, last_name=f"Учебный{i+1}", birth_date=date(1980+i, 1, 15),
)
DrivingLicense.objects.update_or_create(
    owner=owner,
    defaults={"number": f"DEMO{i+1:06}", "issued_on": date(2000+i, 5, 1), "category": "B"},
)
owner.cars.add(
    *(cars[(i+j) % 6] for j in range(count)),
    through_defaults={"started_on": date(2010+i, 1, 1), "ended_on": date(2011+i, 1, 1)},
)
```

`through_defaults` заполняет даты в ассоциативной сущности Ownership. Повторный запуск команды не дублирует учебные связи.

## Задание 2. Фильтрация

Запросы находятся в `cars/queries.py`. Команда выполняет их в PostgreSQL и печатает выборки.

```python
# 1. Машины Toyota
Car.objects.filter(brand="Toyota")
# 2. Владельцы по имени Олег
CarOwner.objects.filter(first_name="Олег")
# 3. Удостоверение случайного владельца по id
owner_id = CarOwner.objects.order_by("?").values_list("id", flat=True).first()
license = DrivingLicense.objects.get(owner_id=owner_id)
# 4. Владельцы красных автомобилей
CarOwner.objects.filter(cars__color="красный").distinct()
# 5. Начало владения в 2010 году
CarOwner.objects.filter(ownerships__started_on__year=2010).distinct()
```

`.distinct()` исключает повтор владельца, если условию соответствуют несколько его машин.

## Задание 3. Агрегация и аннотация

```python
from django.db.models import Count, Max, Min
# 1. Самая ранняя дата выдачи удостоверения
DrivingLicense.objects.aggregate(oldest=Min("issued_on"))
# 2. Самая поздняя дата окончания владения Camry
Ownership.objects.filter(car__model="Camry").aggregate(latest=Max("ended_on"))
# 3. Количество машин каждого владельца
CarOwner.objects.annotate(car_count=Count("cars", distinct=True))
# 4. Количество машин каждой марки
Car.objects.values("brand").annotate(car_count=Count("id")).order_by("brand")
# 5. Владельцы по дате выдачи удостоверения
CarOwner.objects.order_by("license__issued_on", "id").distinct()
```

Дата владения во втором запросе трактуется как окончание периода. Для действующих владений `ended_on=NULL`; `Max` не учитывает NULL. В учебной выборке все периоды завершены.

## Результаты выполнения

| Запрос | Результат на учебных данных |
| --- | --- |
| 2.1. Автомобили Toyota | Camry и Corolla |
| 2.2. Владельцы по имени Олег | Олег Учебный1 |
| 2.3. Случайное удостоверение | `DEMO000006` в этом запуске |
| 2.4. Владельцы красных автомобилей | Олег, Иван, Мария, Елена и Алексей |
| 2.5. Начало владения в 2010 году | Олег Учебный1 |
| 3.1. Первая выдача удостоверения | 1 мая 2000 года |
| 3.2. Последнее окончание владения Camry | 1 января 2017 года |
| 3.3. Число машин у владельцев с ID от 1 до 7 | 1, 2, 3, 1, 2, 3, 1 соответственно |
| 3.4. Число машин по маркам | Toyota — 2, BMW, Hyundai, Kia и Lada — по 1 |
| 3.5. Владельцы по дате выдачи удостоверения | Олег, Анна, Иван, Мария, Пётр, Елена, Алексей (2000–2006 годы) |
