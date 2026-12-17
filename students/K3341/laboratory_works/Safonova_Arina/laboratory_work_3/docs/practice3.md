# Практики 3.1 и 3.2

Сафонова Арина, K3341. Проект `simple_drf_project`.

## 3.1. Запросы Django ORM

[Задание 3.1](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice1/). Использованы модели `Owner`, `License`, `Car` и `Ownership` из практики 2.1.

```bash
python manage.py shell < queries.py
```

### Создание объектов

Функция `create_data()` создаёт по шесть владельцев, автомобилей и удостоверений. Десять записей `Ownership` связывают владельцев и машины с датами начала и окончания владения. При повторном запуске `get_or_create` и `update_or_create` используют существующие записи.

| Владелец | Удостоверение | Выдано | Автомобили | Количество |
| --- | --- | --- | --- | --- |
| Олег Иванов | 7800000001 | 01.05.2007 | Toyota Camry, Toyota Corolla | 2 |
| Анна Петрова | 7800000002 | 01.05.2008 | Ford Focus | 1 |
| Иван Смирнов | 7800000003 | 01.05.2009 | Kia Rio, Ford Fiesta, Skoda Octavia | 3 |
| Елена Волкова | 7800000004 | 01.05.2010 | Toyota Camry | 1 |
| Олег Орлов | 7800000005 | 01.05.2011 | Toyota Corolla, Kia Rio | 2 |
| Мария Белова | 7800000006 | 01.05.2012 | Skoda Octavia | 1 |

### Фильтрация

Обратные связи `cars`, `ownerships` и `licenses` определены через `related_name`. Для поиска владельца по цвету используется связь «многие ко многим» с автомобилями. Дата начала владения хранится в промежуточной модели.

| Запрос | Результат |
| --- | --- |
| `Car.objects.filter(brand='Toyota')` | Camry и Corolla |
| `Owner.objects.filter(first_name='Олег')` | Олег Иванов, Олег Орлов |
| `Owner.objects.filter(cars__color='красный').distinct()` | Олег Иванов, Иван Смирнов, Елена Волкова, Олег Орлов |
| `Owner.objects.filter(ownerships__start_date__year=2010).distinct()` | Анна Петрова |

Удостоверение случайного владельца возвращается как объект `License`. Например, владельцу с `id=6` соответствует удостоверение № 7800000006.

```python
owner_id = Owner.objects.order_by('?').first().id
license_obj = License.objects.get(owner_id=owner_id)
```

### Агрегация и сортировка

```python
License.objects.aggregate(oldest=Min('issued_at'))
Ownership.objects.filter(car__model='Camry').aggregate(
    latest_start=Max('start_date'), latest_end=Max('end_date')
)
Owner.objects.annotate(total=Count('cars', distinct=True))
Car.objects.values('brand').annotate(total=Count('id')).order_by('brand')
Owner.objects.annotate(issued=Min('licenses__issued_at')).order_by('issued').distinct()
```

Первое удостоверение выдано 01.05.2007. Для Camry последняя дата начала владения — 01.06.2012, последняя дата завершённого периода — 31.05.2011. По маркам получены Ford — 2, Kia — 1, Skoda — 1 и Toyota — 2. Количество машин у каждого водителя и порядок по дате выдачи показаны в таблице владельцев.

## 3.2. Django REST Framework

[Задание 3.2](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice2/). В приложении `warriors` у воина может быть одна профессия и несколько навыков. Промежуточная модель `SkillOfWarrior` хранит уровень освоения каждого навыка.

Базовый адрес — `http://127.0.0.1:8001`. Для навыков используется `APIView` с методами `get` и `post`. Представления воинов используют стандартные классы DRF. Данные профессии и навыков загружаются через `select_related` и `prefetch_related`.

| Метод | Путь | Назначение |
| --- | --- | --- |
| GET, POST | `/skills/` | Список навыков и создание по полю `title` |
| GET, POST | `/professions/` | Список профессий и создание по полям `title`, `description` |
| GET, POST | `/warriors/` | Список и создание воинов. Поля `name`, `race`, `level` и `profession` |
| POST | `/abilities/` | Назначение навыка. Поля `warrior`, `skill` и `level` |
| GET | `/warriors/professions/` | Все воины с вложенной профессией |
| GET | `/warriors/skills/` | Все воины с навыками и уровнями их освоения |
| GET | `/warriors/<id>/` | Воин с профессией и навыками |
| PUT, PATCH | `/warriors/<id>/` | Полное или частичное обновление воина |
| DELETE | `/warriors/<id>/` | Удаление воина и его связей с навыками |

Поле `race` принимает значения `s` (студент), `d` (разработчик) или `t` (тимлид). При записи профессия и навык задаются идентификаторами.

Пример ответа `GET /warriors/1/`

```json
{
  "id": 1,
  "name": "Павел",
  "race": "d",
  "level": 12,
  "profession": {"id": 1, "title": "Разработчик", "description": "Разработка API"},
  "skills": [{"warrior": 1, "skill": 1, "title": "Python", "level": 5}]
}
```
