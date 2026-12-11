# Практическая работа 3.2 REST API воинов

## Цель

Освоить создание REST API и сериализацию связей в Django REST Framework.

## Запуск

Выполните из корня репозитория в PowerShell. При запросе введите пароль пользователя `postgres`.

```powershell
psql -h 127.0.0.1 -p 5432 -U postgres -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE lr3_practice32;"
```

Подготовьте файл настроек.

```powershell
poetry install
Copy-Item Lr3/practical_works/practice32/.env.example Lr3/practical_works/practice32/.env
```

В `Lr3/practical_works/practice32/.env` укажите `POSTGRES_USER=postgres`, пароль пользователя в `POSTGRES_PASSWORD` и секретный ключ в `DJANGO_SECRET_KEY`. Оставьте `POSTGRES_PRACTICE32_DB=lr3_practice32`.

```powershell
poetry run python Lr3/practical_works/practice32/manage.py migrate
poetry run python Lr3/practical_works/practice32/manage.py loaddata demo
poetry run python Lr3/practical_works/practice32/manage.py runserver 127.0.0.1:8000
```

## Запросы

Примеры рассчитаны на свежий набор `demo` и выполняются сверху вниз. Запросы с телом отправляйте с заголовком `Content-Type: application/json`.

| Пример HTTP-запроса | Тело JSON | Результат |
|---|---|---|
| `POST /api/skills/` | `{"title":"Навигация"}` | 201, `{"id":3,"title":"Навигация"}` |
| `GET /api/skills/` | | 200, массив навыков с `id` и `title`, включая «Навигация» |
| `GET /api/warriors/professions/` | | 200, массив воинов. У Анны профессия `{"id":1,"title":"Разведчик","description":"Исследует местность"}`, у Олега `null` |
| `GET /api/warriors/skills/` | | 200, массив воинов. У Анны `skills` содержит `{"id":1,"title":"Картография","level":5}` и `{"id":2,"title":"Первая помощь","level":2}` |
| `GET /api/warriors/1/` | | 200, `id`, `name`, `race`, `level`, вложенные `profession` и `skills` |
| `PUT /api/warriors/1/` | `{"name":"Анна","race":"d","level":13,"profession":1}` | 200, уровень 13 и ID профессии 1 |
| `PATCH /api/warriors/1/` | `{"level":14}` | 200, уровень 14. Последующий GET показывает 14 и обе связи |
| `DELETE /api/warriors/1/` | | 204 с пустым телом. Последующий GET возвращает 404 |
