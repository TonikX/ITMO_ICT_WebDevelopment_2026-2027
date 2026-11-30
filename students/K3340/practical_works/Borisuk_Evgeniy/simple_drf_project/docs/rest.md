# Практика 3.2 — Django REST Framework

Условие: [Практическое занятие №3.2](https://docs.google.com/document/d/1PkpwxCUYQ2_Pi8Fpcgno6te3oCQHZfkh03Zxt6DhHSw/edit).
Реализованы задания из разделов APIView и generic views.

## Модели и сериализация

`Warrior` содержит имя, расу (`s`, `d`, `t`), уровень и необязательную профессию.
`Profession` содержит название и описание. `Skill` содержит название.
Связь многие-ко-многим реализована через `SkillOfWarrior`: здесь хранится
уровень освоения конкретного навыка воином. Пара воин–навык уникальна.

Сериализаторы чтения вкладывают профессию и навыки, включая уровень связи.
Сериализатор записи принимает профессию по ID; изменение вложенных навыков
не входит в задания. Явные поля не раскрывают внутренние таблицы пользователей.

## Маршруты

Локальный адрес: `http://127.0.0.1:8001`. Запросы и ответы — JSON.

| Метод и маршрут | Задание | Реализация |
|---|---|---|
| `GET /api/skills/` | Просмотр навыков | `SkillListCreateView`, APIView |
| `POST /api/skills/` | Добавление навыка | `SkillListCreateView`, APIView |
| `GET /api/warriors/professions/` | Все воины с полными профессиями | `WarriorProfessionListView`, ListAPIView |
| `GET /api/warriors/skills/` | Все воины с навыками | `WarriorSkillsListView`, ListAPIView |
| `GET /api/warriors/{id}/` | Один воин с профессией и навыками | `WarriorDetailView`, RetrieveUpdateDestroyAPIView |
| `PUT, PATCH /api/warriors/{id}/` | Редактирование воина | То же представление |
| `DELETE /api/warriors/{id}/` | Удаление воина | То же представление |

Каждый вложенный список возвращается одним HTTP-запросом. Для профессий
`select_related` выполняет один SQL-запрос. Для навыков `prefetch_related`
выполняет три SQL-запроса на весь список, а не по запросу на каждого воина.
Это различие между HTTP-запросом и запросами к БД проверяется тестами.

## Примеры

Перед запросами заполнить каталог командой `manage.py seed_warriors`.
Списки не имеют пагинации в этой отдельной практике.

```sh
curl http://127.0.0.1:8001/api/skills/
curl -X POST http://127.0.0.1:8001/api/skills/ \
  -H 'Content-Type: application/json' -d '{"title":"Django"}'
```

POST возвращает 201 и созданный объект, например:

```json
{"id": 3, "title": "Django"}
```

```sh
curl http://127.0.0.1:8001/api/warriors/professions/
curl http://127.0.0.1:8001/api/warriors/skills/
curl http://127.0.0.1:8001/api/warriors/1/
```

Пример полного ответа GET для одного учебного воина:

```json
{
  "id": 1,
  "race": "s",
  "name": "Алексей",
  "level": 10,
  "profession": {
    "id": 1,
    "title": "Программист",
    "description": "Разработка программ"
  },
  "skills": [
    {"id": 1, "skill": {"id": 1, "title": "Python"}, "level": 10},
    {"id": 2, "skill": {"id": 2, "title": "SQL"}, "level": 10}
  ]
}
```

Редактирование и удаление:

```sh
curl -X PATCH http://127.0.0.1:8001/api/warriors/1/ \
  -H 'Content-Type: application/json' -d '{"level":25}'
curl -X PUT http://127.0.0.1:8001/api/warriors/1/ \
  -H 'Content-Type: application/json' \
  -d '{"name":"Алексей","race":"d","level":30,"profession":1}'
curl -X DELETE http://127.0.0.1:8001/api/warriors/1/
```

PATCH и PUT возвращают 200 и плоскую форму: профессия представлена ID.
DELETE возвращает 204 без тела. Удаляются сам воин и его связи с навыками;
общие навыки и профессии остаются. Отсутствующий ID возвращает 404.
Пустое название, неизвестная раса, отрицательный уровень и отсутствующая
профессия в запросе записи возвращают 400. `profession: null` допустим.
В примерах номера ID относятся к чистой учебной базе; после изменений их
нужно брать из фактических ответов.
