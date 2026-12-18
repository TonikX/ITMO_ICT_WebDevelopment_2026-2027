# Практическое занятие № 3.1

## Django Web framework. Запросы и их выполнение

**Студент:** Нгуен Динь Нам  
**Группа:** K3340

## Задача 1. Создание объектов

### 1.1. Запуск интерактивного режима

Для выполнения практического задания используется проект
`django_project_nguyen` из практической работы 2.1,
расположенный в каталоге `laboratory_work_2/tasks`.

Работа с объектами базы данных осуществляется через
интерактивный интерпретатор Django. Перед его запуском
команда `check` проверяет конфигурацию проекта:

```powershell
python manage.py check
python manage.py shell
```

Проверка конфигурации завершилась без ошибок.
После запуска интерпретатора импортированы модели
из приложения `project_first_app`:

```python
from project_first_app.models import CarOwner, Car, Ownership, DriverLicense
```

Для просмотра существующих записей используется метод
`all()`, который возвращает набор объектов (`QuerySet`)
соответствующей модели:

```python
CarOwner.objects.all()
Car.objects.all()
Ownership.objects.all()
DriverLicense.objects.all()
```

В базе данных уже содержатся сведения о владельцах,
автомобилях и периодах владения. При этом таблица
`DriverLicense` пока не содержит записей.

![Просмотр существующих объектов](img/task_3_1/image.png)

### 1.2. Создание объектов

Для добавления записей в базу данных используются два
способа создания объектов средствами Django ORM.

В первом случае создаётся экземпляр модели `CarOwner`,
который затем сохраняется с помощью метода `save()`:

```python
from datetime import datetime
from django.utils import timezone

owner1 = CarOwner(
    username="practice31_ivan",
    first_name="Ivan",
    last_name="Petrov",
    birth_date=timezone.make_aware(datetime(1985, 5, 15)),
    passport_number="9900000101",
    home_address="Saint Petersburg, Test address 1",
    nationality="Russia"
)
```

Поле `birth_date` имеет тип `DateTimeField`, поэтому функция
`make_aware()` добавляет информацию о часовом поясе.

Поскольку модель `CarOwner` также используется для хранения
учётных записей, метод `set_unusable_password()` отключает
вход по паролю для созданного тестового пользователя.

```python
owner1.set_unusable_password()
owner1.full_clean()
owner1.save()
```

Метод `full_clean()` проверяет данные перед сохранением.
До вызова `save()` значение первичного ключа равно `None`,
а после сохранения объект получает идентификатор `11`.

Для добавления автомобиля применяется второй способ —
метод `objects.create()`:

```python
car1 = Car.objects.create(
    license_plate="A701AA178",
    brand="Toyota",
    model="Camry",
    color="Red"
)
```

Данный метод создаёт экземпляр модели и сразу сохраняет
его в базе данных, поэтому отдельный вызов `save()`
не требуется.

Наличие новых записей проверено с помощью следующих запросов:

```python
CarOwner.objects.get(username="practice31_ivan")
CarOwner.objects.count()

print(car1)
print(car1.pk)
Car.objects.count()
```

В результате количество владельцев увеличилось с 9 до 10,
а автомобилей — с 7 до 8.

![Создание объектов средствами Django ORM](img/task_3_1/image-1.png)

### 1.3. Изменение объектов

Для изменения существующей записи используется ранее
созданный объект `owner1`. Его адрес обновляется путём
присваивания нового значения полю `home_address`:

```python
print(owner1.home_address)

owner1.home_address = "Saint Petersburg, Test address 2"

print(owner1.home_address)
print(CarOwner.objects.get(pk=owner1.pk).home_address)
```

После присваивания новый адрес доступен в экземпляре
модели, однако запрос к базе данных по-прежнему возвращает
прежнее значение.

Для сохранения изменений вызывается метод `save()`:

```python
owner1.save()

print(CarOwner.objects.get(pk=owner1.pk).home_address)
print(owner1.pk)
CarOwner.objects.count()
```

Повторный запрос возвращает обновлённый адрес.
При этом первичный ключ владельца и общее количество
записей остаются неизменными, поскольку Django обновляет
существующую запись, а не создаёт новую.

![Изменение данных владельца](img/task_3_1/image-2.png)

### 1.4. Изменение и добавление many-to-many

Связь между автомобилями и владельцами реализована через
поле `owners` модели `Car` с промежуточной моделью `Ownership`.
Помимо внешних ключей, она хранит даты начала и окончания владения.

Для создания связи между ранее добавленными владельцем
и автомобилем используется метод `objects.create()`:

```python
ownership1 = Ownership.objects.create(
    owner=owner1,
    car=car1,
    start_date=timezone.make_aware(datetime(2010, 6, 15)),
    end_date=None
)
```

Значение `None` в поле `end_date` означает, что дата
окончания владения не указана.

Получить связанные объекты можно в обоих направлениях:

```python
car1.owners.all()
owner1.cars.all()
```

Обратное обращение через `cars` доступно благодаря параметру
`related_name="cars"`, указанному при определении связи
`ManyToManyField`.

Оба запроса возвращают соответствующие объекты:
владельца Petrov Ivan и автомобиль Toyota Camry.

![Создание связи через промежуточную модель](img/task_3_1/image-3.png)

Второй способ предполагает использование метода `add()`.
Для его демонстрации создан ещё один автомобиль:

```python
car2 = Car.objects.create(
    license_plate="A702AA178",
    brand="Toyota",
    model="Corolla",
    color="White"
)

car2.owners.add(
    owner1,
    through_defaults={
        "start_date": timezone.make_aware(datetime(2020, 8, 10)),
        "end_date": None
    }
)
```

Параметр `through_defaults` передаёт значения дополнительных
полей промежуточной модели при создании связи.

Для проверки связанных объектов и периодов владения
выполнены следующие запросы:

```python
owner1.cars.all()
car2.owners.all()

Ownership.objects.filter(owner=owner1)

Ownership.objects.filter(owner=owner1).values(
    "car__brand",
    "car__model",
    "start_date",
    "end_date"
)
```

Теперь с владельцем Petrov Ivan связаны два автомобиля:
Toyota Camry и Toyota Corolla. Запрос с методом `values()`
возвращает марки, модели и соответствующие периоды владения.

![Добавление связи методом add](img/task_3_1/image-4.png)

### Практическое задание 1

#### Создание владельцев автомобилей

Для заполнения базы данных подготовлен набор тестовых
сведений о владельцах. Объект `owner1`, созданный ранее,
включён в список `new_owners`, к которому добавляются
ещё шесть владельцев.

```python
from django.db import transaction

owners_data = [
    ("smirnov", "Smirnov", "Ivan", 1980, 3, 12),
    ("sokolov", "Sokolov", "Oleg", 1988, 7, 20),
    ("ivanov", "Ivanov", "Oleg", 1992, 11, 8),
    ("volkov", "Volkov", "Dmitry", 1983, 4, 25),
    ("kuznetsov", "Kuznetsov", "Alexey", 1978, 9, 17),
    ("popov", "Popov", "Sergey", 1986, 2, 10)
]

new_owners = [owner1]

with transaction.atomic():
    for i, data in enumerate(owners_data, start=2):
        username, last_name, first_name, year, month, day = data
        owner = CarOwner(
            username=f"practice31_{username}",
            last_name=last_name,
            first_name=first_name,
            birth_date=timezone.make_aware(datetime(year, month, day)),
            passport_number=f"99000001{i:02d}",
            home_address=f"Saint Petersburg, Test address {i+1}",
            nationality="Russia"
        )
        owner.set_unusable_password()
        owner.full_clean()
        owner.save()
        new_owners.append(owner)
```

Цикл формирует отдельный экземпляр `CarOwner` для каждого
набора данных. Имена пользователей и номера паспортов
различаются, а даты рождения содержат информацию о часовом
поясе.

Создание записей выполняется внутри транзакции
`transaction.atomic()`. Если при сохранении одного из
владельцев возникает исключение, изменения в базе данных,
выполненные в рамках транзакции, отменяются.

Для проверки добавленных записей выполнены следующие запросы:

```python
for owner in new_owners:
    print(owner.pk, owner.last_name, owner.first_name)

len(new_owners)
CarOwner.objects.count()
CarOwner.objects.filter(username__startswith="practice31_")
```

Фильтрация по префиксу имени пользователя позволяет
отделить новые записи от ранее созданных владельцев.
В список `new_owners` входят семь объектов, а общее
количество владельцев в базе данных составляет 16.

![Добавленные владельцы автомобилей](img/task_3_1/image-5.png)

#### Создание автомобилей

К двум ранее созданным автомобилям Toyota Camry и
Toyota Corolla добавлены ещё четыре автомобиля.
Для дальнейшего выполнения запросов выбраны разные
марки, модели и цвета кузова.

```python
cars_data = [
    ("A703AA178", "Toyota", "RAV4", "Red"),
    ("A704AA178", "Hyundai", "Solaris", "Blue"),
    ("A705AA178", "Kia", "Rio", "Black"),
    ("A706AA178", "Volkswagen", "Polo", "Red")
]

new_cars = [car1, car2]

with transaction.atomic():
    for plate, brand, model, color in cars_data:
        car = Car.objects.create(
            license_plate=plate,
            brand=brand,
            model=model,
            color=color
        )
        new_cars.append(car)
```

Метод `objects.create()` последовательно создаёт записи
на основе подготовленных данных. Каждый автомобиль имеет
собственный государственный регистрационный номер,
а созданные объекты сохраняются в списке `new_cars`
для дальнейшего установления связей с владельцами.

Для проверки записей выполнены следующие запросы:

```python
for car in new_cars:
    print(car.pk, car.license_plate, car.brand, car.model, car.color)

len(new_cars)
Car.objects.count()

Car.objects.filter(brand="Toyota")
Car.objects.filter(color="Red")
```

В ходе практического задания создано шесть автомобилей.
Общее количество записей в таблице увеличилось до 13.
При фильтрации по марке Toyota и цвету Red получено
по три автомобиля.

![Добавленные автомобили](img/task_3_1/image-6.png)

#### Создание водительских удостоверений

Для каждого нового владельца создано водительское
удостоверение категории B. Даты выдачи подобраны с учётом
возраста владельцев, а различные значения этого поля
позволяют в дальнейшем выполнять сортировку и агрегатные запросы.

```python
license_dates = [
    (2005, 5, 15),
    (2000, 6, 12),
    (2008, 8, 20),
    (2012, 12, 10),
    (2003, 7, 18),
    (1998, 9, 25),
    (2006, 3, 15)
]

new_licenses = []

with transaction.atomic():
    for i, (owner, issue) in enumerate(
        zip(new_owners, license_dates), start=1
    ):
        license_obj = DriverLicense(
            owner=owner,
            license_number=f"77{i:08d}",
            license_type="B",
            issue_date=timezone.make_aware(datetime(*issue))
        )
        license_obj.full_clean()
        license_obj.save()
        new_licenses.append(license_obj)
```

Функция `zip()` сопоставляет владельцев из списка
`new_owners` с соответствующими датами выдачи.
Номер удостоверения формируется на основе порядкового
номера владельца и содержит десять цифр.

Поле `owner` связывает удостоверение с конкретным
владельцем через внешний ключ. Перед сохранением
метод `full_clean()` проверяет корректность данных.

Созданные записи проверены следующими запросами:

```python
for lic in new_licenses:
    print(
        lic.owner,
        lic.license_number,
        lic.license_type,
        lic.issue_date.date()
    )

len(new_licenses)
DriverLicense.objects.count()
DriverLicense.objects.filter(owner=owner1)
DriverLicense.objects.filter(owner__in=new_owners).count()
```

Запрос с условием `owner=owner1` возвращает удостоверение
владельца Petrov Ivan, а фильтрация по списку `new_owners`
подтверждает наличие семи удостоверений у добавленных владельцев.

![Созданные водительские удостоверения](img/task_3_1/image-7.png)

#### Создание связей владения

Для установления связей между владельцами и автомобилями
подготовлены данные о периодах владения. При распределении
автомобилей учитывается условие задания: каждому новому
владельцу должно соответствовать от одного до трёх автомобилей.

```python
ownership_data = [
    # Toyota RAV4
    (1, 2, 2010, 2013),
    (2, 2, 2014, 2018),
    (3, 2, 2019, None),

    # Hyundai Solaris
    (1, 3, 2011, 2014),
    (4, 3, 2015, 2019),
    (5, 3, 2020, None),

    # Kia Rio
    (1, 4, 2010, 2012),
    (4, 4, 2013, 2017),
    (6, 4, 2018, None),

    # Volkswagen Polo
    (3, 5, 2013, 2015),
    (5, 5, 2016, 2020),
    (6, 5, 2021, None)
]
```

Каждый элемент списка содержит индекс владельца,
индекс автомобиля, год начала и год окончания владения.
Периоды владения одним автомобилем у разных владельцев
не пересекаются. Значение `None` используется для записей
без указанной даты окончания владения.

Две ранее созданные связи владельца Petrov Ivan включены
в список `new_ownerships`. Остальные записи добавляются
через промежуточную модель `Ownership`:

```python
new_ownerships = [
    ownership1,
    Ownership.objects.get(owner=owner1, car=car2)
]

with transaction.atomic():
    for owner_idx, car_idx, start_year, end_year in ownership_data:
        ownership = Ownership(
            owner=new_owners[owner_idx],
            car=new_cars[car_idx],
            start_date=timezone.make_aware(
                datetime(start_year, 1, 1)
            ),
            end_date=timezone.make_aware(
                datetime(end_year, 12, 31)
            ) if end_year is not None else None
        )
        ownership.full_clean()
        ownership.save()
        new_ownerships.append(ownership)
```

Цикл получает связанные объекты из списков `new_owners`
и `new_cars`, формирует даты владения и сохраняет записи
в базе данных.

Для просмотра автомобилей каждого владельца используется
обратная связь `cars`. Метод `distinct()` исключает
повторяющиеся автомобили при подсчёте:

```python
for owner in new_owners:
    print(owner, ":", list(owner.cars.all()))

for owner in new_owners:
    print(owner, ":", owner.cars.distinct().count())
```

Количество связанных автомобилей различается в зависимости
от владельца и находится в пределах, заданных условием.

![Автомобили новых владельцев](img/task_3_1/image-8.png)


#### Проверка созданных объектов

Функция `all()` используется для проверки количества
автомобилей и наличия водительского удостоверения
у каждого нового владельца:

```python
all(
    1 <= owner.cars.distinct().count() <= 3
    for owner in new_owners
)

all(
    DriverLicense.objects.filter(owner=owner).count() == 1
    for owner in new_owners
)
```

Обе проверки возвращают `True`.

Для определения количества добавленных связей и общего
числа записей выполнены следующие запросы:

```python
len(new_ownerships)
Ownership.objects.filter(owner__in=new_owners).count()

CarOwner.objects.count()
Car.objects.count()
DriverLicense.objects.count()
Ownership.objects.count()
```

| Модель | До выполнения | Добавлено | Всего |
|---|---:|---:|---:|
| CarOwner | 9 | 7 | 16 |
| Car | 7 | 6 | 13 |
| DriverLicense | 0 | 7 | 7 |
| Ownership | 6 | 14 | 20 |

![Проверка результатов заполнения базы данных](img/task_3_1/image-9.png)

## Задача 2. Создание простых запросов

### Практическое задание 2

#### 2.1. Настройка related_name

Для фильтрации объектов по связанным моделям проверены
имена обратных связей, заданные в файле
`project_first_app/models.py`.

| Модель | Поле | related_name |
|---|---|---|
| Car | owners | cars |
| Ownership | owner | ownerships |
| Ownership | car | ownerships |
| DriverLicense | owner | driver_licenses |

Параметр `related_name` позволяет обращаться к связанным
объектам со стороны модели, на которую ссылается поле.

Работа обратных связей проверена в интерактивном режиме:

```python
car1.owners.all()
owner1.cars.all()

print(Ownership._meta.get_field("owner").remote_field.related_name)
print(Ownership._meta.get_field("car").remote_field.related_name)
print(DriverLicense._meta.get_field("owner").remote_field.related_name)
```

Связь `cars` предоставляет доступ к автомобилям владельца,
`ownerships` — к записям о периодах владения,
а `driver_licenses` — к водительским удостоверениям.

Все необходимые имена обратных связей были определены
в ходе предыдущей лабораторной работы, поэтому изменять
модели и создавать дополнительные миграции не потребовалось.

![Проверка обратных связей моделей](img/task_3_1/image-10.png)

#### 2.2. Получение автомобилей марки Toyota

Для поиска автомобилей заданной марки используется метод
`filter()` с условием по полю `brand`:

```python
toyota_cars = Car.objects.filter(brand="Toyota")
toyota_cars.count()
toyota_cars.values("license_plate", "brand", "model", "color")
```

Метод `filter()` возвращает QuerySet, содержащий автомобили
марки Toyota. Метод `count()` определяет количество найденных
записей, а `values()` выводит их регистрационные номера,
марки, модели и цвета.

В выборку вошли три автомобиля: Toyota Camry, Toyota Corolla
и Toyota RAV4.

![Автомобили марки Toyota](img/task_3_1/image-11.png)

#### 2.3. Поиск водителей с именем Олег

Для поиска водителей используется фильтрация по полю
`first_name`. Поскольку имена в базе данных записаны
латиницей, в качестве значения указано `Oleg`.

```python
oleg_drivers = CarOwner.objects.filter(
    first_name="Oleg",
    driver_licenses__isnull=False
).distinct()

oleg_drivers.count()
oleg_drivers.values("id", "last_name", "first_name")
```

Дополнительное условие `driver_licenses__isnull=False`
проверяет наличие водительского удостоверения через
обратную связь с моделью `DriverLicense`.

Метод `distinct()` исключает повторное появление владельца
в выборке при наличии нескольких удостоверений.

Запрос возвращает двух водителей: Sokolov Oleg и Ivanov Oleg.

![Поиск водителей по имени](img/task_3_1/image-12.png)

#### 2.4. Получение водительского удостоверения по ID владельца

Сначала по имени пользователя определяется объект владельца,
после чего извлекается его первичный ключ `pk`:

```python
selected_owner = CarOwner.objects.get(username="practice31_ivan")
owner_id = selected_owner.pk

print(owner_id)
```

Полученный идентификатор используется в качестве условия
поиска водительского удостоверения:

```python
selected_license = DriverLicense.objects.get(owner_id=owner_id)

print(selected_license)
print("Владелец:", selected_license.owner)
print("Номер:", selected_license.license_number)
print("Категория:", selected_license.license_type)
print("Дата выдачи:", selected_license.issue_date.date())
```

Поле `owner_id` позволяет выполнить поиск непосредственно
по значению внешнего ключа. Метод `get()` возвращает
экземпляр модели `DriverLicense`, через который доступны
атрибуты удостоверения и связанный объект владельца.

В результате по идентификатору 11 получено водительское
удостоверение Petrov Ivan категории B, выданное 15 мая 2005 года.

![Получение водительского удостоверения](img/task_3_1/image-13.png)

#### 2.5. Поиск владельцев красных автомобилей

Для поиска владельцев автомобилей красного цвета
используется обратная связь `cars`, определённая
с помощью параметра `related_name`.

```python
red_car_owners = CarOwner.objects.filter(
    cars__color="Red"
).distinct()

red_car_owners
red_car_owners.count()
red_car_owners.values("id", "last_name", "first_name")
```

Выражение `cars__color` позволяет обратиться к полю
`color` связанной модели `Car`. При выполнении запроса
Django ORM объединяет таблицы через промежуточную модель
`Ownership` и отбирает владельцев по цвету автомобиля.

Для просмотра соответствующих автомобилей выполнен
дополнительный запрос:

```python
for owner in red_car_owners:
    print(owner, ":", list(owner.cars.filter(color="Red")))
```

В выборку вошли шесть владельцев. Среди них Ivanov Oleg
связан с двумя красными автомобилями — Toyota RAV4
и Volkswagen Polo. Благодаря методу `distinct()`
этот владелец представлен в результатах только один раз.

![Владельцы красных автомобилей](img/task_3_1/image-14.png)

#### 2.6. Поиск владельцев по году начала владения

Для поиска владельцев, которые приобрели автомобили
в 2010 году, используется обратная связь `ownerships`
с промежуточной моделью `Ownership`.

```python
owners_2010 = CarOwner.objects.filter(
    ownerships__start_date__year=2010
).distinct()

owners_2010
owners_2010.count()
owners_2010.values("id", "last_name", "first_name")
```

Выражение `ownerships__start_date__year` позволяет
обратиться к дате начала владения и выполнить фильтрацию
по её календарному году.

Для просмотра автомобилей и соответствующих дат
начала владения выполнен дополнительный запрос:

```python
for owner in owners_2010:
    for ownership in owner.ownerships.filter(start_date__year=2010):
        print(owner, ":", ownership.car, ownership.start_date.date())
```

В результате найдены два владельца: Smirnov Ivan
и Petrov Ivan. Первый приобрёл Toyota RAV4 и Kia Rio,
а второй — Toyota Camry. Метод `distinct()` исключает
повторное появление владельца в основной выборке,
если несколько его автомобилей соответствуют условию.

![Поиск владельцев по году начала владения](img/task_3_1/image-15.png)

## Задача 3. Агрегация и аннотация запросов

### Практическое задание 3

#### 3.1. Определение даты выдачи самого старого водительского удостоверения

Для определения наиболее ранней даты выдачи водительского
удостоверения используется агрегатная функция `Min()`,
применяемая к полю `issue_date`.

```python
from django.db.models import Min, Max, Count

oldest_license = DriverLicense.objects.aggregate(
    oldest_date=Min("issue_date")
)

oldest_license
print(oldest_license["oldest_date"].date())
```

Метод `aggregate()` выполняет вычисление по всей выборке
и возвращает словарь, в котором ключ `oldest_date`
содержит минимальное значение даты выдачи.

Для получения сведений о соответствующем удостоверении
результат агрегации используется в качестве условия фильтрации:

```python
DriverLicense.objects.filter(
    issue_date=oldest_license["oldest_date"]
).values(
    "owner__last_name",
    "owner__first_name",
    "license_number",
    "issue_date"
)
```

Самое раннее водительское удостоверение принадлежит
Kuznetsov Alexey и было выдано 25 сентября 1998 года.

![Определение минимальной даты выдачи удостоверения](img/task_3_1/image-16.png)

#### 3.2. Определение самой поздней даты начала владения автомобилем

Для выполнения запроса выбран автомобиль Toyota RAV4,
для которого в базе данных хранится несколько периодов
владения.

Сначала записи модели `Ownership` фильтруются по марке
и модели связанного автомобиля:

```python
rav4_ownerships = Ownership.objects.filter(
    car__brand="Toyota",
    car__model="RAV4"
)

rav4_ownerships.values(
    "owner__last_name",
    "owner__first_name",
    "start_date",
    "end_date"
)
```

К полученной выборке применяется агрегатная функция
`Max()`, которая определяет максимальное значение
поля `start_date`:

```python
latest_ownership = rav4_ownerships.aggregate(
    latest_date=Max("start_date")
)

latest_ownership
print(latest_ownership["latest_date"].date())
```

Для получения сведений о соответствующем владельце
найденная дата используется в качестве условия фильтрации:

```python
rav4_ownerships.filter(
    start_date=latest_ownership["latest_date"]
).values(
    "owner__last_name",
    "owner__first_name",
    "car__model",
    "start_date"
)
```

Наиболее поздняя дата начала владения Toyota RAV4 —
1 января 2019 года. Она соответствует записи
о владельце Ivanov Oleg, для которой дата окончания
владения не указана.

![Определение максимальной даты начала владения](img/task_3_1/image-17.png)

#### 3.3. Подсчёт количества автомобилей у каждого водителя

Для подсчёта автомобилей используется метод `annotate()`
в сочетании с агрегатной функцией `Count()`. В выборку
включаются только владельцы, имеющие водительское
удостоверение.

```python
drivers_car_count = CarOwner.objects.filter(
    driver_licenses__isnull=False
).annotate(
    car_count=Count("cars", distinct=True)
).order_by("-car_count", "last_name", "first_name")
```

Метод `annotate()` добавляет к каждому объекту вычисляемый
атрибут `car_count`, содержащий количество связанных
автомобилей. Параметр `distinct=True` исключает повторный
подсчёт одного автомобиля при наличии нескольких связанных
записей.

Результаты сортируются по количеству автомобилей
в порядке убывания, а при равных значениях — по фамилии
и имени водителя.

```python
drivers_car_count.values(
    "id",
    "last_name",
    "first_name",
    "car_count"
)

for driver in drivers_car_count:
    print(driver, ":", driver.car_count)

drivers_car_count.count()
```

Наибольшее количество автомобилей связано со Smirnov Ivan.
В истории его владения зарегистрированы три автомобиля,
тогда как у Sokolov Oleg — один. У остальных водителей
насчитывается по два автомобиля.

![Количество автомобилей у каждого водителя](img/task_3_1/image-18.png)

#### 3.4. Подсчёт количества автомобилей каждой марки

Для определения количества автомобилей каждой марки
записи модели `Car` группируются по полю `brand`.
В каждой группе подсчитывается количество автомобилей
с помощью функции `Count()`:

```python
cars_by_brand = Car.objects.values("brand").annotate(
    car_count=Count("id")
).order_by("-car_count", "brand")

cars_by_brand

for item in cars_by_brand:
    print(item["brand"], ":", item["car_count"])
```

Вызов `values("brand")` перед `annotate()` определяет
поле группировки, что соответствует операции `GROUP BY`
в SQL. Результаты сортируются по количеству автомобилей
в порядке убывания, а при равных значениях — по названию марки.

Наиболее многочисленной маркой в базе данных является
Toyota, за ней следует Kia. Остальные марки представлены
одним автомобилем каждая.

Для проверки результатов группировки сумма полученных
значений сравнивается с общим количеством записей:

```python
cars_by_brand.count()
sum(item["car_count"] for item in cars_by_brand)
Car.objects.count()

sum(item["car_count"] for item in cars_by_brand) == Car.objects.count()
```

Результат сравнения равен `True`: все 13 автомобилей
распределены по 10 группам.

![Количество автомобилей каждой марки](img/task_3_1/image-19.png)

#### 3.5. Сортировка владельцев по дате выдачи водительского удостоверения

Для сортировки всех владельцев по дате выдачи водительского
удостоверения используется обратная связь `driver_licenses`.
Метод `annotate()` в сочетании с функцией `Min()` определяет
наиболее раннюю дату выдачи удостоверения для каждого владельца.

```python
from django.db.models import F, Min

owners_by_license_date = CarOwner.objects.annotate(
    first_issue_date=Min("driver_licenses__issue_date")
).order_by(
    F("first_issue_date").asc(nulls_last=True),
    "pk"
).distinct()
```

Выражение `F()` позволяет обратиться к вычисляемому атрибуту
`first_issue_date`. Параметр `nulls_last=True` помещает
владельцев без водительских удостоверений в конец списка,
а дополнительная сортировка по `pk` определяет порядок
записей при совпадении дат.

Метод `distinct()` исключает повторяющиеся записи из выборки.

Для просмотра результатов выводятся имена владельцев
и даты выдачи удостоверений. При отсутствии удостоверения
отображается сообщение «Нет удостоверения»:

```python
for owner in owners_by_license_date:
    print(
        owner, ":",
        owner.first_issue_date.date()
        if owner.first_issue_date
        else "Нет удостоверения"
    )
```

Список начинается с Kuznetsov Alexey, получившего
удостоверение в сентябре 1998 года. Далее владельцы
располагаются в порядке возрастания даты выдачи,
а записи без удостоверений находятся в конце выборки.

Полнота выборки и отсутствие повторяющихся записей
проверяются по первичным ключам:

```python
owner_ids = list(
    owners_by_license_date.values_list("pk", flat=True)
)

len(owner_ids)
len(owner_ids) == len(set(owner_ids))

owners_by_license_date.count() == CarOwner.objects.count()
```

Обе проверки возвращают `True`. В выборку вошли все
16 владельцев, включая тех, у кого отсутствует
водительское удостоверение. Первичные ключи полученных
объектов не повторяются.

![Сортировка владельцев по дате выдачи удостоверения](img/task_3_1/image-20.png)
![Сортировка владельцев по дате выдачи удостоверения](img/task_3_1/image-21.png)