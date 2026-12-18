# Практическое занятие № 3.2

## Django REST Framework

**Студент:** Нгуен Динь Нам  
**Группа:** K3340

## 1. Подготовка проекта

### 1.1. Установка Django REST Framework

Для выполнения практического задания используется виртуальное
окружение `.venv`, созданное в корне репозитория.

Библиотека Django REST Framework устанавливается с помощью
следующей команды:

```powershell
python -m pip install "Django==3.2.25" "djangorestframework==3.14.0"
```

Версия Django REST Framework выбрана с учётом совместимости
с Django 3.2.25, используемым в предыдущих практических работах.

Для проверки установленных компонентов используются команды:

```powershell
python --version
python -m django --version
python -m pip show djangorestframework
python -m pip check
```

![Проверка рабочего окружения](img/task_3_2/image.png)

### 1.2. Создание и настройка проекта

В каталоге `laboratory_work_3/task_3_2` создан отдельный
проект `warriors_project` и подключено приложение `warriors_app`:

```powershell
python -m django startproject warriors_project .
python manage.py startapp warriors_app
```

![Создание проекта и приложения](img/task_3_2/image-1.png)

В файле `warriors_project/settings.py` библиотека
`rest_framework` и созданное приложение добавлены
в список `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'warriors_app',
]
```

В качестве системы управления базами данных используется
SQLite. Такой подход позволяет выполнять практическое
задание независимо от проекта предыдущей лабораторной работы.

### 1.3. Создание моделей данных

В файле `warriors_app/models.py` определены четыре модели
в соответствии с предметной областью практического задания.

| Модель | Назначение |
|---|---|
| `Warrior` | Хранит имя, расу, уровень и профессию воина |
| `Profession` | Содержит название и описание профессии |
| `Skill` | Хранит наименование умения |
| `SkillOfWarrior` | Связывает воина с умением и определяет уровень его освоения |

Между моделями `Profession` и `Warrior` установлена связь
«один ко многим» через поле `profession`.

Связь «многие ко многим» между `Warrior` и `Skill`
реализована через промежуточную модель `SkillOfWarrior`,
которая дополнительно хранит уровень освоения умения.

```python
skill = models.ManyToManyField(
    'Skill',
    verbose_name='Умения',
    through='SkillOfWarrior',
    related_name='warrior_skils'
)
```

Модель `Skill`, используемая в первом практическом задании,
имеет следующую структуру:

```python
class Skill(models.Model):
    """Описание умений."""

    title = models.CharField(
        max_length=120,
        verbose_name='Наименование'
    )

    def __str__(self):
        return self.title
```

Поле `title` предназначено для хранения названия умения,
а его максимальная длина ограничена 120 символами.

### 1.4. Создание и применение миграций

После определения моделей выполняются проверка конфигурации,
создание миграции и её применение к базе данных:

```powershell
python manage.py check
python manage.py makemigrations warriors_app
python manage.py migrate
python manage.py showmigrations warriors_app
```

Миграции формируют структуру таблиц и связи между ними
в базе данных SQLite.

![Создание и применение миграций](img/task_3_2/image-2.png)

## 2. Практическое задание. Эндпоинты для скилов

В соответствии с заданием реализованы два эндпоинта
для просмотра и добавления умений на основе класса `APIView`.

| HTTP-метод | Эндпоинт | Назначение |
|---|---|---|
| GET | `/war/skills/` | Получение списка умений |
| POST | `/war/skill/create/` | Создание нового умения |

### 2.1. Создание сериализатора

В файле `warriors_app/serializers.py` определён сериализатор
для модели `Skill`:

```python
from rest_framework import serializers
from .models import Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ("id", "title")
```

Класс `ModelSerializer` формирует поля сериализатора
на основе соответствующей модели Django.

Параметр `fields` определяет состав данных, передаваемых
через API. Один сериализатор используется как для представления
существующих объектов, так и для проверки данных при создании
нового умения.

### 2.2. Реализация представлений на основе APIView

В файле `warriors_app/views.py` созданы два представления.
Первое обрабатывает GET-запросы и возвращает список умений:

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Skill
from .serializers import SkillSerializer


class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        serializer = SkillSerializer(skills, many=True)

        return Response({"Skills": serializer.data})
```

Метод `all()` получает записи модели `Skill` из базы данных,
а параметр `many=True` позволяет сериализатору обработать
коллекцию объектов.

Полученные данные передаются в объект `Response`
под ключом `Skills`.

Второе представление отвечает за создание нового умения:

```python
class SkillCreateView(APIView):
    def post(self, request):
        skill = request.data.get("skill")

        serializer = SkillSerializer(data=skill)
        serializer.is_valid(raise_exception=True)
        skill_saved = serializer.save()

        return Response(
            {
                "Success": f"Skill '{skill_saved.title}' created successfully."
            },
            status=status.HTTP_201_CREATED
        )
```

Представление извлекает данные из тела запроса по ключу
`skill` и передаёт их сериализатору.

Метод `is_valid()` проверяет входные данные. Если проверка
проходит успешно, вызов `save()` создаёт запись в базе данных.
В ответ клиент получает сообщение об успешном выполнении
операции со статусом `201 Created`.

### 2.3. Настройка URL

Маршруты представлений определены в файле
`warriors_app/urls.py`:

```python
from django.urls import path

from .views import SkillAPIView, SkillCreateView

app_name = "warriors_app"

urlpatterns = [
    path("skills/", SkillAPIView.as_view(), name="skill_list"),
    path("skill/create/", SkillCreateView.as_view(), name="skill_create"),
]
```

Маршруты приложения подключены к основному файлу
`warriors_project/urls.py` через функцию `include()`:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("war/", include("warriors_app.urls")),
]
```

Префикс `war/` объединяет эндпоинты приложения,
а метод `as_view()` преобразует представление на основе
класса в вызываемый обработчик запроса.

### 2.4. Проверка POST-запроса

После запуска сервера Django:

```powershell
python manage.py runserver
```

для проверки создания умения используется встроенный
интерфейс Django REST Framework по адресу:

`http://127.0.0.1:8000/war/skill/create/`

В теле POST-запроса передаются данные в формате JSON:

```json
{
    "skill": {
        "title": "Python"
    }
}
```

Сервер возвращает статус `201 Created` и сообщение:

```json
{
    "Success": "Skill 'Python' created successfully."
}
```

Полученный статус подтверждает успешное создание
новой записи.

![Создание умения через POST-запрос](img/task_3_2/image-3.png)

### 2.5. Проверка GET-запроса

Для просмотра созданных умений выполняется GET-запрос
по адресу:

`http://127.0.0.1:8000/war/skills/`

Сервер возвращает статус `200 OK` и следующий ответ:

```json
{
    "Skills": [
        {
            "id": 1,
            "title": "Python"
        },
        {
            "id": 2,
            "title": "Django"
        },
        {
            "id": 3,
            "title": "Python"
        }
    ]
}
```

Каждый объект содержит идентификатор и название умения.
В выборке присутствуют две записи с названием `Python`,
поскольку поле `title` не имеет ограничения уникальности.
При этом записи обладают различными первичными ключами.

![Получение списка умений](img/task_3_2/image-4.png)

### 2.6. Проверка валидации входных данных

Для проверки обработки некорректных данных отправлен
POST-запрос с пустым названием умения:

```json
{
    "skill": {
        "title": ""
    }
}
```

Сериализатор отклоняет переданные данные, а сервер
возвращает статус `400 Bad Request`:

```json
{
    "title": [
        "This field may not be blank."
    ]
}
```

Параметр `raise_exception=True` в методе `is_valid()`
вызывает исключение при обнаружении ошибки валидации.
В результате выполнение представления прерывается
до вызова метода `save()`, поэтому запись с пустым
названием не создаётся.

![Проверка валидации входных данных](img/task_3_2/image-5.png)

## 3. Практическое задание. CRUD-эндпоинты для воинов

Для работы с объектами модели `Warrior` реализованы
эндпоинты на основе Generic API Views. Они обеспечивают
получение списка воинов со связанными данными, просмотр
отдельного объекта, редактирование и удаление записей.

### 3.1. Создание сериализаторов

В файле `warriors_app/serializers.py` определены
сериализаторы для представления основной информации
о воинах и данных связанных моделей.

Ранее созданный `SkillSerializer` используется повторно,
а для модели `Profession` добавлен отдельный сериализатор:

```python
from rest_framework import serializers
from .models import Warrior, Profession, Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ("id", "title")


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ("id", "title", "description")
```

Базовый сериализатор `WarriorSerializer` определяет
состав полей модели `Warrior`:

```python
class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = (
            "id",
            "race",
            "name",
            "level",
            "profession",
            "skill"
        )
        read_only_fields = ("skill",)
```

Поле `skill` доступно только для чтения, поскольку связь
между воинами и умениями реализована через промежуточную
модель `SkillOfWarrior`, содержащую дополнительное поле
`level`.

Для получения подробной информации о связанных объектах
созданы вложенные сериализаторы:

```python
class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorSkillSerializer(WarriorSerializer):
    skill = SkillSerializer(many=True, read_only=True)


class WarriorDetailSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)
    skill = SkillSerializer(many=True, read_only=True)
```

Наследование от `WarriorSerializer` позволяет использовать
общий набор полей без повторного описания структуры модели.

Вложенный `ProfessionSerializer` возвращает сведения
о профессии вместо её идентификатора. Для поля `skill`
используется параметр `many=True`, так как одному воину
может соответствовать несколько умений.

### 3.2. Реализация представлений на основе Generic API Views

В файл `warriors_app/views.py` добавлены пять представлений
для работы с моделью `Warrior`. В отличие от `APIView`,
generic-классы содержат готовую реализацию стандартных
операций с объектами.

```python
from rest_framework import generics

from .models import Warrior
from .serializers import (
    WarriorSerializer,
    WarriorProfessionSerializer,
    WarriorSkillSerializer,
    WarriorDetailSerializer
)


class WarriorProfessionListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.select_related(
        "profession"
    ).prefetch_related("skill").order_by("id")

    serializer_class = WarriorProfessionSerializer


class WarriorSkillListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related("skill").order_by("id")
    serializer_class = WarriorSkillSerializer


class WarriorDetailAPIView(generics.RetrieveAPIView):
    queryset = Warrior.objects.select_related(
        "profession"
    ).prefetch_related("skill")

    serializer_class = WarriorDetailSerializer


class WarriorDeleteAPIView(generics.DestroyAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


class WarriorUpdateAPIView(generics.UpdateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer
```

Атрибут `queryset` определяет набор объектов,
с которыми работает представление, а `serializer_class`
задаёт способ их представления и обработки.

| Класс | HTTP-методы | Назначение |
|---|---|---|
| `ListAPIView` | GET | Получение списка объектов |
| `RetrieveAPIView` | GET | Получение отдельного объекта |
| `UpdateAPIView` | PUT, PATCH | Обновление объекта |
| `DestroyAPIView` | DELETE | Удаление объекта |

Для оптимизации обращения к связанным таблицам применяются
методы `select_related()` и `prefetch_related()`.

Первый получает данные профессии вместе с объектом воина
с помощью SQL JOIN. Второй предварительно загружает связанные
умения отдельным запросом, сокращая количество обращений
к базе данных при сериализации списка объектов.

Представления для просмотра и добавления умений,
реализованные в предыдущем задании, сохранены.

### 3.3. Настройка URL

В файле `warriors_app/urls.py` зарегистрированы маршруты
для новых представлений:

```python
urlpatterns = [
    path("skills/", SkillAPIView.as_view(), name="skill_list"),
    path("skill/create/", SkillCreateView.as_view(), name="skill_create"),

    path(
        "warriors/professions/",
        WarriorProfessionListAPIView.as_view(),
        name="warrior_professions"
    ),
    path(
        "warriors/skills/",
        WarriorSkillListAPIView.as_view(),
        name="warrior_skills"
    ),
    path(
        "warriors/<int:pk>/",
        WarriorDetailAPIView.as_view(),
        name="warrior_detail"
    ),
    path(
        "warriors/<int:pk>/delete/",
        WarriorDeleteAPIView.as_view(),
        name="warrior_delete"
    ),
    path(
        "warriors/<int:pk>/update/",
        WarriorUpdateAPIView.as_view(),
        name="warrior_update"
    ),
]
```

Параметр `pk` передаёт первичный ключ объекта
из URL в соответствующее представление.
Generic-классы используют этот идентификатор для поиска
записи в базе данных.

| HTTP-метод | Эндпоинт | Назначение |
|---|---|---|
| GET | `/war/warriors/professions/` | Список воинов с профессиями |
| GET | `/war/warriors/skills/` | Список воинов с умениями |
| GET | `/war/warriors/{id}/` | Подробная информация о воине |
| PUT, PATCH | `/war/warriors/{id}/update/` | Редактирование воина |
| DELETE | `/war/warriors/{id}/delete/` | Удаление воина |

### 3.4. Создание тестовых данных

Для проверки разработанных эндпоинтов база данных
заполнена тестовыми записями через интерактивный
интерпретатор Django:

```powershell
python manage.py shell
```

После импорта моделей созданы две профессии:

```python
from warriors_app.models import Warrior, Profession, Skill, SkillOfWarrior

profession1, _ = Profession.objects.get_or_create(
    title="Backend Developer",
    defaults={
        "description": "Разработка серверной части приложений"
    }
)

profession2, _ = Profession.objects.get_or_create(
    title="Team Lead",
    defaults={
        "description": "Управление командой разработчиков"
    }
)
```

Метод `get_or_create()` возвращает существующий объект
при наличии соответствующей записи или создаёт новый
с указанными значениями.

Далее добавлены три воина с различными характеристиками:

```python
warrior1, _ = Warrior.objects.get_or_create(
    name="Ivan Petrov",
    defaults={
        "race": "d",
        "level": 15,
        "profession": profession1
    }
)

warrior2, _ = Warrior.objects.get_or_create(
    name="Oleg Smirnov",
    defaults={
        "race": "t",
        "level": 25,
        "profession": profession2
    }
)

warrior3, _ = Warrior.objects.get_or_create(
    name="Alexey Sokolov",
    defaults={
        "race": "s",
        "level": 5,
        "profession": None
    }
)
```

У первых двух воинов указаны профессии, а третий объект
создан без связанных данных для проверки обработки
пустых значений и последующего удаления через API.

Для установления связей использованы умения Python
и Django, добавленные в предыдущем задании:

```python
python_skill = Skill.objects.get(pk=1)
django_skill = Skill.objects.get(pk=2)

SkillOfWarrior.objects.get_or_create(
    warrior=warrior1,
    skill=python_skill,
    defaults={"level": 10}
)

SkillOfWarrior.objects.get_or_create(
    warrior=warrior1,
    skill=django_skill,
    defaults={"level": 8}
)

SkillOfWarrior.objects.get_or_create(
    warrior=warrior2,
    skill=python_skill,
    defaults={"level": 20}
)

SkillOfWarrior.objects.get_or_create(
    warrior=warrior2,
    skill=django_skill,
    defaults={"level": 18}
)
```

Промежуточная модель хранит не только связь между воином
и умением, но и индивидуальный уровень его освоения.

Созданные объекты и связи проверены следующими запросами:

```python
for warrior in Warrior.objects.all():
    print(
        warrior.pk,
        warrior.name,
        warrior.level,
        warrior.profession,
        list(warrior.skill.all())
    )

SkillOfWarrior.objects.values(
    "warrior__name",
    "skill__title",
    "level"
)

Warrior.objects.count()
Profession.objects.count()
Skill.objects.count()
SkillOfWarrior.objects.count()
```

В результате сформирован следующий набор тестовых данных:

| ID | Имя | Уровень | Профессия | Умения |
|---|---|---:|---|---|
| 1 | Ivan Petrov | 15 | Backend Developer | Python, Django |
| 2 | Oleg Smirnov | 25 | Team Lead | Python, Django |
| 3 | Alexey Sokolov | 5 | — | — |

Уровни освоения умений различаются для каждого воина,
несмотря на использование одних и тех же объектов `Skill`.

![Создание и проверка тестовых данных](img/task_3_2/image-6.png)
![Создание и проверка тестовых данных](img/task_3_2/image-7.png)

### 3.5. Получение списка воинов с профессиями

Для получения полной информации о всех воинах
и их профессиях выполняется GET-запрос:

`GET /war/warriors/professions/`

Обработка запроса осуществляется представлением
`WarriorProfessionListAPIView`, которое использует
вложенный сериализатор `WarriorProfessionSerializer`.

Сервер возвращает статус `200 OK` и список воинов
в формате JSON.

Пример одного из объектов ответа:

```json
{
    "id": 1,
    "race": "d",
    "name": "Ivan Petrov",
    "level": 15,
    "profession": {
        "id": 1,
        "title": "Backend Developer",
        "description": "Разработка серверной части приложений"
    },
    "skill": [1, 2]
}
```

В поле `profession` содержится не только идентификатор,
но и название профессии с её описанием. Для воина,
не имеющего профессии, возвращается значение `null`.

Таким образом, информация о воинах и связанных
с ними профессиях доступна в рамках одного HTTP-запроса
без необходимости дополнительных обращений к API.

![Получение списка воинов с профессиями](img/task_3_2/image-8.png)

### 3.6. Получение списка воинов с умениями

Для получения информации о всех воинах и связанных
с ними умениях выполняется GET-запрос:

`GET /war/warriors/skills/`

Представление `WarriorSkillListAPIView` использует
сериализатор `WarriorSkillSerializer`, в котором поле
`skill` представлено вложенным сериализатором
`SkillSerializer` с параметром `many=True`.

Сервер возвращает статус `200 OK` и список воинов
с подробной информацией об их умениях.

Пример одного из объектов ответа:

```json
{
    "id": 2,
    "race": "t",
    "name": "Oleg Smirnov",
    "level": 25,
    "profession": 2,
    "skill": [
        {
            "id": 1,
            "title": "Python"
        },
        {
            "id": 2,
            "title": "Django"
        }
    ]
}
```

В отличие от предыдущего эндпоинта, поле `skill`
содержит список вложенных объектов с идентификаторами
и названиями умений, а профессия представлена
её идентификатором.

Для воина, не имеющего умений, возвращается пустой список.

![Получение списка воинов с умениями](img/task_3_2/image-9.png)

### 3.7. Получение подробной информации о воине по ID

Для получения подробной информации об отдельном воине
выполняется GET-запрос с указанием его идентификатора:

`GET /war/warriors/1/`

Представление `WarriorDetailAPIView` на основе класса
`RetrieveAPIView` выполняет поиск объекта по первичному
ключу и передаёт его в сериализатор `WarriorDetailSerializer`.

Сервер возвращает статус `200 OK` и следующий ответ:

```json
{
    "id": 1,
    "race": "d",
    "name": "Ivan Petrov",
    "level": 15,
    "profession": {
        "id": 1,
        "title": "Backend Developer",
        "description": "Разработка серверной части приложений"
    },
    "skill": [
        {
            "id": 1,
            "title": "Python"
        },
        {
            "id": 2,
            "title": "Django"
        }
    ]
}
```

В отличие от предыдущих эндпоинтов, данный запрос
возвращает информацию только об одном воине.
Поля `profession` и `skill` одновременно содержат
подробные сведения о связанных объектах благодаря
использованию вложенных сериализаторов.

![Получение подробной информации о воине](img/task_3_2/image-10.png)

### 3.8. Редактирование информации о воине

Для редактирования информации о воине используется
представление `WarriorUpdateAPIView`, наследуемое
от класса `UpdateAPIView`.

Эндпоинт поддерживает два HTTP-метода: PUT для полного
обновления доступных для записи полей и PATCH для
частичного обновления объекта.

#### Обновление с помощью PUT

Для изменения информации о воине с идентификатором 1
выполняется запрос:

`PUT /war/warriors/1/update/`

В теле запроса передаются новые значения полей:

```json
{
    "race": "t",
    "name": "Nguyen Dinh Nam",
    "level": 4,
    "profession": 2
}
```

Сервер возвращает статус `200 OK` и обновлённые данные:

```json
{
    "id": 1,
    "race": "t",
    "name": "Nguyen Dinh Nam",
    "level": 4,
    "profession": 2,
    "skill": [1, 2]
}
```

В результате изменены имя, раса, уровень и профессия
воина. Первичный ключ объекта и связанные умения
остались без изменений.

![Редактирование информации о воине методом PUT](img/task_3_2/image-11.png)

#### Частичное обновление с помощью PATCH

Для проверки частичного обновления выполняется запрос:

`PATCH /war/warriors/1/update/`

В теле запроса передаётся только поле, значение
которого необходимо изменить:

```json
{
    "level": 10
}
```

Сервер возвращает статус `200 OK` и следующие данные:

```json
{
    "id": 1,
    "race": "t",
    "name": "Nguyen Dinh Nam",
    "level": 10,
    "profession": 2,
    "skill": [1, 2]
}
```

Уровень воина изменился с 4 до 10, при этом остальные
поля сохранили свои значения.

Метод PATCH позволяет обновлять отдельные атрибуты
объекта без повторной передачи остальных данных.

![Частичное обновление информации о воине методом PATCH](img/task_3_2/image-12.png)

### 3.9. Удаление воина по ID

Для удаления воина по его идентификатору используется
представление `WarriorDeleteAPIView`, наследуемое
от класса `DestroyAPIView`.

В качестве тестового объекта выбран воин Alexey Sokolov
с идентификатором 3.

Для удаления записи выполняется запрос:

`DELETE /war/warriors/3/delete/`

Сервер возвращает статус `204 No Content`, который
подтверждает успешное выполнение операции. Тело ответа
при этом отсутствует.

![Удаление воина по ID](img/task_3_2/image-13.png)

Для проверки результата выполняется повторный запрос
на получение информации об удалённом воине:

`GET /war/warriors/3/`

Сервер возвращает статус `404 Not Found`:

```json
{
    "detail": "Not found."
}
```

Полученный ответ подтверждает, что запись с указанным
идентификатором больше не существует.

![Проверка отсутствия удалённого воина](img/task_3_2/image-14.png)

Дополнительно выполнен запрос на получение списка
оставшихся воинов:

`GET /war/warriors/professions/`

Сервер возвращает статус `200 OK`. В списке остались
два воина, а изменения, внесённые ранее с помощью
методов PUT и PATCH, сохранились.

![Список воинов после удаления](img/task_3_2/image-15.png)

