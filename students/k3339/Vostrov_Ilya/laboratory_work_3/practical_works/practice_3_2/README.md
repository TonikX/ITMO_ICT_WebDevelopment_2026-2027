# Практика 3.2 — Django REST Framework

Востров Илья Анатольевич. Модели: Warrior, Profession, Skill, SkillOfWarrior. Профессия — связь 1:M, навыки — M:N с уровнем владения.

## Запуск

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 8002
```

Откройте браузер по адресу `http://127.0.0.1:8002/skills/`. Для практики доступ открыт (без Djoser), как в методичке. Можно выполнять запросы через интерфейс DRF или curl.

## Задание 1 — APIView

| Метод | URL | Действие |
|---|---|---|
| GET | `/skills/` | Все навыки |
| POST | `/skills/` | Создать навык, тело `{"title":"Git"}` |

## Задание 2 — generic-классы

| Метод | URL | Действие |
|---|---|---|
| GET | `/warriors/professions/` | Все воины с вложенными профессиями |
| GET | `/warriors/skills/` | Все воины с вложенными навыками и уровнями |
| GET | `/warriors/1/` | Воин по ID, профессия и навыки |
| PATCH | `/warriors/1/` | Изменить, например `{"level":15}` |
| PUT | `/warriors/1/` | Заменить поля, например `{"name":"Алексей","race":"s","level":15,"profession":1}` |
| DELETE | `/warriors/1/` | Удалить воина |

Дополнительные методы для наполнения: GET/POST `/professions/`, GET/POST `/assignments/` и POST `/warriors/create/`. Тела соответственно `{"title":"Тест","description":"Описание"}`, `{"warrior":1,"skill":2,"level":10}`, `{"name":"Новый","race":"s","level":5,"profession":1}`. Если связь уже существует, укажите другую пару.

`SkillAPIView` самостоятельно обрабатывает GET и POST. Generic-классы предоставляют стандартные операции. Вложенные сериализаторы выводят полные данные связанных объектов, а сериализатор записи принимает ID профессии. `select_related` и `prefetch_related` заранее загружают связи.

Ожидается три воина и два навыка после seed. Проверку можно запустить командой `python manage.py test`.
