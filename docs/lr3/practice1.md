# Практика 3.1 — Django ORM

Востров Илья Анатольевич, К3339. Тема по методичке — автовладельцы. Проект 2.1 не приложен, поэтому минимальная модель восстановлена: CarOwner, Car, DriverLicense, Ownership. Связь M:N хранит даты владения. Все данные учебные.

## Запуск (из папки practice_3_1)

```bash
python -m pip install -r requirements.txt
python manage.py makemigrations cars
python manage.py migrate
python manage.py practice_queries
```

Все три задания находятся в `cars/management/commands/practice_queries.py`. Команда создаёт данные, выполняет запросы и печатает объекты в консоль. Повторный запуск не создаёт дубликаты демонстрационных записей.

## Задание 1

Семь владельцев, шесть автомобилей, семь удостоверений. Для каждого владельца 1–3 машины. Даты владения одной машиной не пересекаются. Всего 12 связей владения. Данные создаются через `get_or_create`, чтобы команда была повторяемой.

## Задание 2

| Запрос | Метод | Ожидаемый результат |
|---|---|---|
| Toyota | `Car.objects.filter(brand='Toyota')` | Camry, Corolla |
| Олег | `CarOwner.objects.filter(first_name='Олег')` | Олег Иванов, Олег Сидоров |
| Случайный владелец и удостоверение | `order_by('?').first().pk`, `DriverLicense.objects.get(owner_id=owner_id)` | Удостоверение случайного владельца |
| Красные машины | `filter(cars__color='красный').distinct()` | Олег Иванов, Анна Петрова, Мария Смирнова, Иван Волков |
| Владение с 2010 | `filter(ownerships__start_date__year=2010)` | Олег Иванов |

## Задание 3

| Запрос | Метод | Ожидаемый результат |
|---|---|---|
| Самая ранняя выдача прав | Min | 2000-06-01 |
| Самое позднее начало владения Camry | Max | 2016-01-01 |
| Машины каждого владельца | annotate + Count | 2, 1, 3, 1, 2, 1, 2 |
| Машины каждой марки | values + annotate + Count | Toyota: 2, остальные марки: по 1 |
| Сортировка по выдаче прав | order_by + distinct | Иванов, Петрова, Сидоров, Смирнова, Волков, Орлов, Кузнецова |

`related_name` позволяет обращаться к связанным полям в фильтрах. `distinct()` убирает дубли после соединения таблиц. `aggregate()` возвращает общий итог, `annotate()` добавляет показатель к каждой записи, `values()` задаёт группировку.

Ожидаемые результаты рассчитаны по исходным данным, не являются фактическим логом запуска. Синтаксис проверен; запуск Django необходимо выполнить локально.

## Подготовка окружения

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Команды запуска выполняются из папки соответствующей практики. Используется SQLite.

## Код запросов

```python
from datetime import date
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Min, Max, Count
from cars.models import CarOwner, Car, DriverLicense, Ownership

class Command(BaseCommand):
    help = 'Решение всех трёх заданий практики 3.1'
    @transaction.atomic
    def handle(self, *args, **kwargs):
        print('Задание 1. Создание объектов')
        # get_or_create позволяет повторять запуск без дубликатов.
        cars = []
        for i,(brand,model,color) in enumerate([('Toyota','Camry','красный'),('Toyota','Corolla','белый'),
                ('Kia','Rio','красный'),('Ford','Focus','синий'),('Lada','Vesta','чёрный'),('Hyundai','Solaris','серый')],1):
            car,_ = Car.objects.get_or_create(plate=f'DEMO-{i}', defaults={'brand':brand,'model':model,'color':color})
            cars.append(car)
        names = [('Олег','Иванов'),('Анна','Петрова'),('Олег','Сидоров'),('Мария','Смирнова'),
                 ('Иван','Волков'),('Павел','Орлов'),('Елена','Кузнецова')]
        links = [[0,1],[2],[3,4,5],[0],[1,2],[3],[4,5]]
        for i,(name,surname) in enumerate(names):
            owner,_ = CarOwner.objects.get_or_create(first_name=name,last_name=surname,birth_date=date(1980+i,5,10))
            DriverLicense.objects.get_or_create(owner=owner, defaults={'number':f'LIC-{i+1}', 'issued_at':date(2000+i,6,1)})
            for j in links[i]:
                # Каждый последующий собственник получает машину в более позднем году.
                year = 2010+i*2
                Ownership.objects.get_or_create(owner=owner,car=cars[j],start_date=date(year,1,1),defaults={'end_date':date(year+1,12,31)})
            print(owner, owner.license, list(owner.cars.all()))
        print('\nЗадание 2. Фильтрация')
        print('1. Toyota:', list(Car.objects.filter(brand='Toyota')))
        print('2. Олег:', list(CarOwner.objects.filter(first_name='Олег')))
        owner_id = CarOwner.objects.order_by('?').first().pk
        print('3. Удостоверение по ID', owner_id, DriverLicense.objects.get(owner_id=owner_id))
        print('4. Владельцы красных:', list(CarOwner.objects.filter(cars__color='красный').distinct()))
        print('5. Владение с 2010:', list(CarOwner.objects.filter(ownerships__start_date__year=2010).distinct()))
        print('\nЗадание 3. Агрегация и сортировка')
        print('1. Самое раннее удостоверение:', DriverLicense.objects.aggregate(oldest=Min('issued_at')))
        print('2. Последнее начало владения Camry:', Ownership.objects.filter(car__model='Camry').aggregate(latest=Max('start_date')))
        print('3. Число машин по владельцам:')
        for owner in CarOwner.objects.annotate(car_count=Count('cars',distinct=True)).order_by('pk'):
            print(owner, owner.car_count)
        print('4. По маркам:', list(Car.objects.values('brand').annotate(total=Count('pk')).order_by('brand')))
        print('5. По дате удостоверения:', list(CarOwner.objects.order_by('license__issued_at').distinct()))
```

## Вывод

Использованы создание записей, фильтрация по связям, агрегация и группировка. Команда выводит результаты всех заданий.

[Методичка практики 3.1](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice1/).
