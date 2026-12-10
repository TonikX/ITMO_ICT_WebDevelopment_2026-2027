# Практика 3.2 — REST API воинов

Создайте отдельную PostgreSQL-базу `lr3_practice32`. Из корня репозитория запустите:

```powershell
poetry install
Copy-Item Lr3/practical_works/.env.example Lr3/practical_works/.env
```

Заполните параметры подключения и секретный ключ в новом `.env`. Затем примените миграции, загрузите демонстрационные данные в пустую базу и запустите API:

```powershell
poetry run python Lr3/practical_works/manage.py migrate
poetry run python Lr3/practical_works/manage.py loaddata demo
poetry run python Lr3/practical_works/manage.py runserver 127.0.0.1:8000
```

## Запросы

Все пути начинаются с `/api/`. Примеры рассчитаны на свежий набор `demo` и выполняются сверху вниз.

| Метод и путь | Тело запроса | Пример результата |
|---|---|---|
| POST `skills/` | `{"title":"Навигация"}` | 201, `{"id":3,"title":"Навигация"}` |
| GET `skills/` | | 200, массив навыков с `id` и `title`, включая «Навигация» |
| GET `warriors/professions/` | | 200, массив воинов. У Анны профессия `{"id":1,"title":"Разведчик","description":"Исследует местность"}`, у Олега `null` |
| GET `warriors/skills/` | | 200, массив воинов. У Анны `skills` содержит `{"id":1,"title":"Картография","level":5}` и `{"id":2,"title":"Первая помощь","level":2}` |
| GET `warriors/1/` | | 200, `id`, `name`, `race`, `level`, вложенные `profession` и `skills` |
| PUT `warriors/1/` | `{"name":"Анна","race":"d","level":13,"profession":1}` | 200, уровень 13 и ID профессии 1 |
| PATCH `warriors/1/` | `{"level":14}` | 200, уровень 14. Последующий GET показывает 14 и обе связи |
| DELETE `warriors/1/` | | 204 с пустым телом. Последующий GET возвращает 404 |

Пример команды в PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/warriors/1/
Invoke-RestMethod http://127.0.0.1:8000/api/warriors/1/ -Method Patch -ContentType 'application/json' -Body '{"level":14}'
```

При записи `profession` передаётся как ID или `null`. Вложенный список навыков доступен для чтения. Пустое название навыка, недопустимое значение `race` и отрицательный уровень возвращают HTTP 400.

[Методичка практики 3.2](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice2/)
