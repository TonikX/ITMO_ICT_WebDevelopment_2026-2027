# Практические работы №3.1 и №3.2

---

## Практическая работа №3.1: Запросы в Django ORM

**Расположение проекта:** `students/K3341/practical_works/Tyunyaev_Nikita/simple_django_web_project/`

### Модели данных (`owners_app/models.py`)

Модель пользователя `CarOwner` унаследована от `AbstractUser` (ПР 2.3) с дополнительными полями (`birth_date`, `passport_number`, `home_address`, `nationality`). Связь многие-ко-многим с моделью `Car` реализована через промежуточную модель `Ownership` с явным указанием `related_name`:

```python
class CarOwner(AbstractUser):
    birth_date = models.DateField(null=True, blank=True)
    passport_number = models.CharField(max_length=20, blank=True)
    home_address = models.CharField(max_length=255, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    cars = models.ManyToManyField("Car", through="Ownership", related_name="owners")

class DriverLicense(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="licenses")
    license_number = models.CharField(max_length=20, unique=True)
    license_type = models.CharField(max_length=10)
    issue_date = models.DateField()

class Ownership(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ownerships")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="ownerships")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
```

### Выполненные запросы (`run_queries_3_1.py`)

#### Задание 1. Создание 7 автовладельцев, 6 автомобилей, прав и владений
Заполнение реализовано через `seed_practice_3_1()` в management-команде `python manage.py run_queries_3_1`.

#### Задание 2. Фильтрация и `related_name`
```python
# 1. Все автомобили марки "Toyota"
toyota_cars = Car.objects.filter(brand="Toyota")

# 2. Все водители с именем "Олег"
oleg_drivers = CarOwner.objects.filter(first_name="Олег")

# 3. Удостоверение случайного владельца по id
random_owner = CarOwner.objects.filter(licenses__isnull=False).order_by("id").first()
owner_license = DriverLicense.objects.get(owner_id=random_owner.id)

# 4. Владельцы красных машин
red_car_owners = CarOwner.objects.filter(cars__color="Красный").distinct()

# 5. Владельцы с датой начала владения с 2010 года (через related_name="ownerships")
owners_since_2010 = CarOwner.objects.filter(ownerships__start_date__year__gte=2010).distinct()
```

#### Задание 3. Агрегация, аннотация и сортировка
```python
# 1. Дата выдачи самого старого водительского удостоверения
oldest_license_date = DriverLicense.objects.aggregate(oldest_date=Min("issue_date"))

# 2. Самая поздняя дата начала владения моделью Camry
latest_camry_ownership = Ownership.objects.filter(car__model="Camry").aggregate(
    latest_date=Max("start_date")
)

# 3. Количество машин для каждого водителя
cars_per_driver = CarOwner.objects.filter(is_superuser=False).annotate(
    car_count=Count("cars", distinct=True)
)

# 4. Количество машин каждой марки (GROUP BY)
cars_per_brand = Car.objects.values("brand").annotate(brand_count=Count("id")).order_by("-brand_count")

# 5. Все автовладельцы, отсортированные по дате выдачи ВУ с distinct()
owners_sorted_by_license = (
    CarOwner.objects.filter(licenses__isnull=False)
    .order_by("licenses__issue_date")
    .distinct()
)
```

#### Результат выполнения команды `python manage.py run_queries_3_1`:
```text
Создано автовладельцев: 7, автомобилей: 6

--- Задание 2. Фильтрация ---
1. Toyota: [<Car: Toyota Camry (A101AA78, Красный)>, <Car: Toyota Corolla (B202BB78, Белый)>, <Car: Toyota RAV4 (M606MM78, Серый)>]
2. Водители с именем Олег: [<CarOwner: Смирнов Олег>, <CarOwner: Кузнецов Олег>]
3. Удостоверение владельца id=1: 78AA100001 (B) — Смирнов Олег
4. Владельцы красных машин: [<CarOwner: Смирнов Олег>, <CarOwner: Петров Иван>, <CarOwner: Волков Дмитрий>]
5. Владельцы с датой владения >= 2010: [<CarOwner: Смирнов Олег>, <CarOwner: Кузнецов Олег>, <CarOwner: Петров Иван>, <CarOwner: Соколова Анна>, <CarOwner: Волков Дмитрий>, <CarOwner: Морозова Елена>, <CarOwner: Тюняев Никита>]

--- Задание 3. Агрегация и аннотация ---
1. Самое старое ВУ: {'oldest_date': datetime.date(2004, 11, 2)}
2. Самая поздняя дата владения Camry: {'latest_date': datetime.date(2012, 5, 1)}
3. Кол-во машин у каждого водителя: [('Смирнов Олег', 2), ('Кузнецов Олег', 1), ('Петров Иван', 2), ('Соколова Анна', 1), ('Волков Дмитрий', 2), ('Морозова Елена', 1), ('Тюняев Никита', 2)]
4. Кол-во машин по маркам: [{'brand': 'Toyota', 'brand_count': 3}, {'brand': 'Kia', 'brand_count': 1}, {'brand': 'Hyundai', 'brand_count': 1}, {'brand': 'BMW', 'brand_count': 1}]
5. Владельцы, отсортированные по дате ВУ: ['Петров Иван', 'Смирнов Олег', 'Волков Дмитрий', 'Кузнецов Олег', 'Соколова Анна', 'Морозова Елена', 'Тюняев Никита']
```

---

## Практическая работа №3.2: Django REST Framework (`warriors_project`)

**Расположение проекта:** `students/K3341/practical_works/Tyunyaev_Nikita/simple_drf_project/`

### Реализованные эндпоинты (`warriors_app/urls.py`)

| Метод | URL | Описание | Класс |
|---|---|---|---|
| `GET` | `/war/skills/` | Просмотр всех умений | `SkillAPIView` (`APIView`) |
| `POST` | `/war/skills/create/` | Создание нового умения | `SkillCreateAPIView` (`APIView`) |
| `GET` | `/war/warriors/professions/` | Все воины с вложенными профессиями (1 запрос) | `WarriorProfessionsListAPIView` |
| `GET` | `/war/warriors/skills/` | Все воины с вложенными умениями (1 запрос) | `WarriorSkillsListAPIView` |
| `GET` | `/war/warriors/<id>/` | Полная информация о воине (профессия + умения) | `WarriorDetailAPIView` |
| `PUT`/`PATCH` | `/war/warriors/<id>/update/` | Редактирование воина | `WarriorUpdateAPIView` |
| `DELETE` | `/war/warriors/<id>/delete/` | Удаление воина | `WarriorDeleteAPIView` |

### Тестирование практических работ
- ПР 3.1: `uv run python manage.py test owners_app` — **2 теста пройдены (`OK`)**.
- ПР 3.2: `uv run python manage.py test warriors_app` — **3 теста пройдены (`OK`)**.
