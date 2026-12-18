# Практика 3.2 — Django REST Framework

В отдельном приложении `practice_32` определены `Warrior`, `Profession`, `Skill`, `SkillOfWarrior`. Воин имеет одну профессию (FK) и много умений (M:N), уровень освоения хранится в `SkillOfWarrior`. В `views.py` используются APIView для просмотра и создания скилов и generic-классы для остальных эндпоинтов. `seed_demo` добавляет воина, профессию и два умения.

Все маршруты имеют префикс `/practice/3.2/` и требуют авторизации (токен или сессия).

| Метод и маршрут после префикса | Назначение |
| --- | --- |
| GET `skills/` | Просмотр умений |
| POST `skills/` | Создание умения, тело `{"title":"Python"}` |
| GET/POST `professions/` | Список и создание профессии (`title`, `description`) |
| GET/POST `warriors/` | Список и создание воина (`name`, `race`, `level`, `profession` — ID) |
| GET/POST `warrior-skills/` | Список и назначение умения воину (`warrior`, `skill`, `level`) |
| GET/PUT/PATCH/DELETE `warrior-skills/<id>/` | Просмотр, изменение или удаление связи |
| GET `warriors/professions/` | Все воины и вложенные профессии |
| GET `warriors/skills/` | Все воины и вложенные умения |
| GET `warriors/<id>/` | Воин, его профессия, умения и уровни освоения |
| PUT/PATCH `warriors/<id>/` | Редактирование воина |
| DELETE `warriors/<id>/` | Удаление воина и записей его умений |

Пример POST `warriors/`: `{"name":"Alex","race":"d","level":20,"profession":1}`. Значения `race`: `s` (student), `d` (developer), `t` (teamlead). Для добавления связи с умением POST `warrior-skills/`: `{"warrior":1,"skill":1,"level":15}`.

Пример PATCH `warriors/1/`: `{"level":25}`. Вложенные ответы формируются с помощью `ProfessionSerializer` и `SkillSerializer`; связи меняются через отдельный ресурс.

[Задание практики 3.2](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice2/).
