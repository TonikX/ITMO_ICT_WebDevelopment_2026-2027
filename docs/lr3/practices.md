# Практические работы 3.1 и 3.2

Обе практики находятся в проекте `students/K3339/Kolpakov_Artem/laboratory_work_3`. У них отдельные приложения и таблицы. Модели альпинистского клуба от моделей практик не зависят.

## Практика 3.1. Запросы Django ORM

Код: `practical_work_3_1/models.py` и `practical_work_3_1/management/commands/practice_3_1.py`.

Приложение содержит модели автовладельца, удостоверения, автомобиля и владения из предметной области практики 2.1. Удостоверение связано с владельцем отношением 1:1, владельцы и автомобили — отношением N:M через таблицу владения с датами.

После настройки PostgreSQL и применения миграций:

```bash
python manage.py practice_3_1
```

Команда выполняет все три практических задания и выводит результаты в терминал. Повторный запуск не создаёт дубликаты. Полный вывод выполненного запуска находится в `practical_work_3_1/result.txt`.

### Задание 1. Создание объектов

Созданы семь владельцев, шесть машин и семь водительских удостоверений. Каждый владелец связан с одной, двумя или тремя машинами через `Ownership`; всего 13 записей владения.

В команде применяются `get_or_create`, чтобы данные можно было добавлять повторно. Принцип создания отдельной связи соответствует примеру из практики:

```python
Ownership.objects.get_or_create(
    owner=owner,
    car=car,
    start_date=date(2010, 7, 1),
)
```

| Владелец | Число автомобилей |
| --- | ---: |
| Олег Иванов | 1 |
| Анна Петрова | 2 |
| Иван Сидоров | 3 |
| Мария Орлова | 1 |
| Павел Соколов | 2 |
| Елена Волкова | 3 |
| Дмитрий Смирнов | 1 |

В наборе есть Toyota Camry, Toyota Corolla, Lada Vesta, Kia Rio, Skoda Octavia и Renault Logan. Красными являются Camry и Vesta.

### Задание 2. Фильтрация

Все машины марки Toyota:

```python
Car.objects.filter(brand="Toyota")
```

Результат: Camry и Corolla.

Водители по имени Олег:

```python
Owner.objects.filter(first_name="Олег")
```

Результат: Олег Иванов.

Удостоверение произвольно выбранного владельца по ID:

```python
owner_id = owners[0].id
license_object = DrivingLicense.objects.get(owner_id=owner_id)
```

Возвращается объект `DrivingLicense`, а не словарь. Для Олега Иванова это удостоверение `7800000000`.

Владельцы красных машин:

```python
Owner.objects.filter(cars__color="красный").distinct()
```

Результат: Олег Иванов, Анна Петрова, Иван Сидоров, Елена Волкова и Дмитрий Смирнов. `distinct()` убирает повторение человека, если красных машин у него несколько.

Владельцы с началом владения в 2010 году:

```python
Owner.objects.filter(ownerships__start_date__year=2010).distinct()
```

Результат: Олег Иванов.

### Задание 3. Агрегация, аннотация и сортировка

Дата выдачи самого старого удостоверения:

```python
DrivingLicense.objects.aggregate(Min("issued_at"))
```

Результат: `2005-06-01`.

Самая поздняя дата начала владения машиной модели Camry:

```python
Ownership.objects.filter(car__model="Camry").aggregate(Max("start_date"))
```

Результат: `2016-07-01`. Под датой владения здесь понимается дата его начала.

Число машин у каждого водителя:

```python
Owner.objects.annotate(cars_count=Count("cars", distinct=True))
```

Результат приведён в таблице задания 1.

Число машин каждой марки:

```python
Car.objects.values("brand").annotate(cars_count=Count("id")).order_by("brand")
```

Результат: Toyota — 2; Kia, Lada, Renault и Skoda — по 1.

Владельцы по дате выдачи удостоверения:

```python
Owner.objects.order_by("license__issued_at", "id").distinct()
```

Результат: Олег Иванов (2005), Анна Петрова (2006), Иван Сидоров (2007), Мария Орлова (2008), Павел Соколов (2009), Елена Волкова (2010), Дмитрий Смирнов (2011).

## Практика 3.2. Django REST Framework

Код расположен в `practical_work_3_2`. Модель из примера сохранена: `Warrior`, `Profession`, `Skill`, `SkillOfWarrior`. Профессия необязательна, а связь со скилом содержит уровень освоения.

Все запросы требуют авторизации. Для этой учебной части право записи есть у любого авторизованного пользователя. Получение токена описано в [документации API](api.md).

### Все endpoint-ы практики

| Метод | Путь | Назначение |
| --- | --- | --- |
| GET / POST | `/practice/warriors/skills/` | Список и создание скилов через `APIView` |
| GET / POST | `/practice/warriors/professions/` | Список и создание профессий |
| GET / POST | `/practice/warriors/` | Список и создание воинов |
| GET / POST | `/practice/warriors/skill-links/` | Просмотр и назначение скилов с уровнем |
| GET | `/practice/warriors/with-professions/` | Полная информация о воинах и профессиях одним запросом |
| GET | `/practice/warriors/with-skills/` | Полная информация о воинах и скилах одним запросом |
| GET | `/practice/warriors/<id>/` | Воин, его профессия и скилы |
| PUT / PATCH | `/practice/warriors/<id>/` | Изменение воина |
| DELETE | `/practice/warriors/<id>/` | Удаление воина |

GET возвращает HTTP 200, POST — HTTP 201, успешные PUT/PATCH — HTTP 200, DELETE — HTTP 204. Ошибочные данные дают HTTP 400, отсутствие записи — HTTP 404, отсутствие токена — HTTP 401. Списки generic-представлений имеют обычную пагинацию DRF по 20 записей; список скилов через `APIView` возвращает массив без пагинации.

### Задание. Добавление и просмотр скилов

POST `/practice/warriors/skills/`:

```json
{"title":"Python"}
```

HTTP 201:

```json
{"id":1,"title":"Python"}
```

GET `/practice/warriors/skills/`:

```json
[{"id":1,"title":"Python"}]
```

В `SkillAPIView` явно написаны методы `get` и `post`. Метод `post` создаёт `SkillSerializer`, вызывает `is_valid(raise_exception=True)`, затем `save()` и возвращает сериализованные данные.

### Подготовка воина и его скила

Создание профессии — POST `/practice/warriors/professions/`:

```json
{"title":"Разработчик","description":"Пишет программы"}
```

Поля `title` и `description` обязательны. Ответ содержит эти поля и новый `id`.

Создание воина — POST `/practice/warriors/`:

```json
{"race":"d","name":"Иван","level":10,"profession":1}
```

`race` и `name` обязательны. Значения `race`: `s` — student, `d` — developer, `t` — teamlead. `level` — неотрицательное целое число, по умолчанию 0. `profession` — ID или `null`, поле необязательно. Ответ содержит `id` и перечисленные поля.

Назначение скила — POST `/practice/warriors/skill-links/`:

```json
{"warrior":1,"skill":1,"level":5}
```

`warrior` и `skill` обязательны; уровень по умолчанию 0 и не может быть отрицательным. Ответ дополнительно содержит `id` связи и `skill_info` с `id` и названием скила. Одинаковая пара «воин — скил» не может быть добавлена повторно.

ID в примерах условные: в следующих запросах нужно использовать значения из ответов POST.

### Задание. Воины и профессии

GET `/practice/warriors/with-professions/` возвращает в `results`:

```json
[
  {
    "id":1,"race":"d","name":"Иван","level":10,
    "profession":{"id":1,"title":"Разработчик","description":"Пишет программы"}
  }
]
```

Используется вложенный `ProfessionSerializer`. Если профессии нет, поле равно `null`.

### Задание. Воины и скилы

GET `/practice/warriors/with-skills/` возвращает в `results`:

```json
[
  {
    "id":1,"race":"d","name":"Иван","level":10,"profession":1,
    "skills":[
      {"id":1,"warrior":1,"skill":1,"skill_info":{"id":1,"title":"Python"},"level":5}
    ]
  }
]
```

Вложенный сериализатор показывает и сам скил, и уровень его освоения из промежуточной таблицы.

### Задание. Полная информация о воине

GET `/practice/warriors/1/` возвращает один объект с теми же полями, что и предыдущий пример, а также `profession_info`:

```json
{"id":1,"title":"Разработчик","description":"Пишет программы"}
```

`profession` остаётся ID для редактирования, `profession_info` доступно только для чтения. `skills` также доступно только для чтения: назначение выполняется через `skill-links`.

### Задание. Изменение и удаление воина

PATCH `/practice/warriors/1/`:

```json
{"level":15,"name":"Иван Сидоров"}
```

Можно изменять `race`, `name`, `level`, `profession`. PUT требует обязательные поля `race` и `name`; PATCH меняет только переданные поля. Ответ содержит обновлённого воина с вложенной информацией.

DELETE `/practice/warriors/1/` удаляет воина и его связи со скилами. Профессия и сами скилы сохраняются. Ответ — HTTP 204 без тела.
