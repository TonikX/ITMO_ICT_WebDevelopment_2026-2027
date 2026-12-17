# Практики 3.1 и 3.2

Кудрявцев Кирилл, К3342. Практики выполнены в продолжение проекта
`students/K3342/practical_works/Kudryavtsev_Kirill/simple_django_web_project`.

## Практика 3.1: запросы Django ORM

Модели автовладельцев и машин взяты из практик 2.1–2.3. Связь между ними —
`ManyToManyField` через `Ownership`. Для обратных запросов на `Ownership.owner`
и `Ownership.car` добавлен `related_name='ownerships'`.

После настройки PostgreSQL и миграций запустить:

```sh
python manage.py practice3_queries
```

Команда создаёт 7 учебных автовладельцев, 6 машин, 7 удостоверений и 14 записей
о владении. Повторный запуск не создаёт копии. Затем выводит все запросы задания:
машины Toyota, водителя по имени, удостоверение по id владельца, владельцев
красных машин, владение с 2011 года, самое старое удостоверение, последнюю дату
владения Corolla, число машин по владельцам и маркам, сортировку по выдаче удостоверения.
Используются `filter()`, проход по обратной связи `ownerships__`, `distinct()`,
`aggregate(Min/Max)` и `annotate(Count)`.

## Практика 3.2: Django REST Framework

В том же проекте добавлено приложение `warriors`. Модели: `Profession`, `Skill`,
`Warrior` и промежуточная `WarriorSkill`, которая хранит уровень владения умением.
Один воин может иметь несколько умений, одно умение — принадлежать нескольким
воинам. Сериализаторы превращают модели и вложенные связи в JSON.

| Метод | Адрес | Назначение |
| --- | --- | --- |
| GET, POST | `/api/skills/` | Просмотр и добавление умений через `APIView` |
| GET, POST | `/api/warriors/` | Список и создание воинов |
| GET | `/api/warriors/professions/` | Список воинов с вложенными профессиями |
| GET | `/api/warriors/skills/` | Список воинов с вложенными умениями |
| GET, PUT, PATCH, DELETE | `/api/warriors/{id}/` | Просмотр, изменение и удаление воина |

Пример создания умения: `POST /api/skills/` с JSON `{"title": "Python"}`.
Пример создания воина: `POST /api/warriors/` с JSON
`{"name": "Олег", "race": "d", "level": 20, "profession": 1}`.
Профессию сначала добавляют в Django-admin. Умения воина задают там же через
встроенную форму `WarriorSkill`.

Проверка на PostgreSQL: `python manage.py test -v 2` — 7 тестов, все прошли.
`python manage.py check` — без замечаний. `makemigrations --check --dry-run` —
изменений нет.
