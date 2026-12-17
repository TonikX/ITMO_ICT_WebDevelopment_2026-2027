# Практики 3.1 и 3.2

## Практика 3.1 — Django ORM: запросы

Выполнена на копии проекта с автомобилями из ЛР2
(`laboratory_work_3/practice_3_1/django_project_zhurbina`). В модели
добавлены `related_name`, сделаны миграции, запросы оформлены скриптом
`practice_3_1.py` и выполнены через `manage.py shell`.

### Задание 1. Создание объектов

Создано 7 автовладельцев, 6 автомобилей, 7 удостоверений, 11 владений.
Продемонстрированы оба способа создания:

```python
# через конструктор + save(): объект сначала в памяти
camry = Car(brand="Toyota", car_model="Camry", color="красный", plate_number="А123ВВ77")
camry.save()

# через менеджер objects.create(): сразу в БД
corolla = Car.objects.create(brand="Toyota", car_model="Corolla", ...)

# связь m2m через ассоциативную сущность — запись сквозной модели
Ownership.objects.create(owner=oleg, car=camry, date_start=date(2016, 5, 10))

# и метод .add() с through_defaults (у сквозной модели обязательные поля)
dmitry.cars.add(vesta, through_defaults={"date_start": date(2022, 1, 15)})
```

### Задание 2. Фильтрация

```python
Car.objects.filter(brand="Toyota")                          # машины марки Toyota
User.objects.filter(first_name="Олег")                      # водители по имени
DriverLicense.objects.get(owner_id=random_owner.id)         # удостоверение по id владельца
User.objects.filter(cars__color="красный").distinct()       # владельцы красных машин (m2m)
User.objects.filter(ownerships__date_start__year__gte=2010).distinct()  # владение с 2010
```

Фрагмент вывода:

```text
2.1. Все машины марки Toyota:
   Toyota Camry (О456ГХ77)   Toyota Camry (А123ВВ77)   Toyota Corolla (В456ЕК77)
2.4. Все владельцы красных машин:  Смирнов Олег, Васильев Пётр
2.5. Владельцы с годом владения >= 2010:  8 владельцев
```

### Задание 3. Агрегация и аннотация

```python
DriverLicense.objects.aggregate(oldest_license=Min("date_issued"))     # Min по таблице
Ownership.objects.values("car__car_model").annotate(latest_date=Max("date_start"))  # GROUP BY
User.objects.annotate(cars_count=Count("ownerships"))                  # поле к каждому объекту
Car.objects.values("brand").annotate(cars_count=Count("id"))           # GROUP BY по маркам
User.objects.filter(licenses__isnull=False).order_by("licenses__date_issued").distinct()
```

Фрагмент вывода:

```text
3.1. Дата выдачи самого старшего удостоверения: 1998-05-15
3.4. Количество машин каждой марки:
   BMW -> 2   Ford -> 1   Honda -> 1   Kia -> 1   Lada -> 2   Toyota -> 3
3.5. Автовладельцы по дате выдачи удостоверения:
   Новикова Ольга (1998-05-15) -> ... -> Журбина Марина (2022-07-14)
```

Полный вывод скрипта — `practice_3_1/django_project_zhurbina/practice_3_1_output.txt`.

---

## Практика 3.2 — Django REST Framework

Выполнена на учебном проекте «воины»
(`laboratory_work_3/practice_3_2_warriors/warriors_project`): модели
`Warrior` (m2m `skill` через `SkillOfWarrior`, FK `profession`),
`Profession`, `Skill`, `SkillOfWarrior`; сериализаторы и эндпоинты DRF.

### Сериализаторы

Плоские (`ModelSerializer`), низкоуровневый с ручным `create()` для создания
умений и вложенные — профессия и умения с уровнем освоения:

```python
class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)                 # вложенный FK
    race = serializers.CharField(source="get_race_display", read_only=True)  # choices человекочитаемо
    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]

class WarriorSkillsSerializer(serializers.ModelSerializer):
    skills = WarriorSkillEntrySerializer(source="skillofwarrior_set", many=True, read_only=True)  # m2m через through
    ...
```

### Эндпоинты

| Метод и путь | Что делает |
|---|---|
| `GET/POST /api/skills/` | список умений / создание (APIView) |
| `GET /api/warriors/` | плоский список воинов (связи — id) |
| `GET /api/warriors/professions/` | воины + вложенные профессии |
| `GET /api/warriors/skills/` | воины + умения с уровнями (m2m) |
| `POST /api/warriors/create/` | создание воина |
| `GET /api/warrior/<id>/full/` | воин по id: профессия + умения |
| `PATCH /api/warrior/<id>/update/` | редактирование |
| `DELETE /api/warrior/<id>/delete/` | удаление (204) |

### Примеры ответов

```json
GET /api/warriors/skills/
[{"id": 2, "name": "Дмитрий Мартынов", "race": "developer", "level": 66,
  "skills": [{"skill": {"id": 1, "title": "Python"}, "level": 95},
             {"skill": {"id": 2, "title": "Django"}, "level": 80}]}]

DELETE /api/warrior/5/delete/   -> HTTP 204 No Content
GET    /api/warrior/5/full/     -> HTTP 404 (после удаления)
```

Проверка всех эндпоинтов выполнена через curl; вывод сохранён в
`practice_3_2_warriors/warriors_project/practice_3_2_output.txt`.
