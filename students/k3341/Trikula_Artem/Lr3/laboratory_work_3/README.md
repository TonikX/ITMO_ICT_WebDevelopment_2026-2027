# ЛР 3. API аэропорта

## Запуск Swagger UI

Понадобятся Python 3.13 или новее, Poetry и запущенный PostgreSQL.
Выполните из корня каталога студента в PowerShell.

```powershell
poetry install
if (-not (Test-Path Lr3/laboratory_work_3/.env)) {
    Copy-Item Lr3/laboratory_work_3/.env.example Lr3/laboratory_work_3/.env
}
createdb -h 127.0.0.1 -U postgres lr3_airport_demo
```

В `.env` задайте свой `DJANGO_SECRET_KEY`, укажите параметры подключения к PostgreSQL, `DJANGO_DEBUG=true` и `POSTGRES_AIRPORT_DB=lr3_airport_demo`. Если `.env` уже есть, отредактируйте его с сохранением своих настроек подключения.

```powershell
poetry run python Lr3/laboratory_work_3/manage.py migrate
poetry run python Lr3/laboratory_work_3/manage.py seed_airport_demo
poetry run python Lr3/laboratory_work_3/manage.py runserver 127.0.0.1:8000
```

- [Swagger UI](http://127.0.0.1:8000/api/airport/docs/)
- [Схема OpenAPI](http://127.0.0.1:8000/api/airport/schema/)

Раскройте операцию и нажмите **Try it out**, затем **Execute**. Параметры пути, фильтры и тела запросов подставляются из схемы. Сценарии ниже рассчитаны на исходное состояние учебной базы.

## Сценарии

| Что проверить | Запрос | Ожидаемый результат |
|---|---|---|
| Создать компанию | `POST /api/airport/companies/` | `201`, новая компания |
| Прочитать и обновить учебную компанию | `GET` и `PATCH /api/airport/companies/9001/` | `200` |
| Удалить запасную компанию | `DELETE /api/airport/companies/9002/` | `204` |
| Прочитать остановку с составным ключом | `GET /api/airport/flight-stops/DEMO-101/1/` | `200` |
| Найти маршруты с загрузкой ниже 50 % | `GET /api/airport/analytics/routes/below-load/?percent=50` | `200`, в ответе есть маршрут `9001` |
| Назначить место 1C | `POST /api/airport/tickets/9001/assign-seat/` | `200`, поле `seat` равно `9003` |
| Отменить билет с местом 1B | `POST /api/airport/tickets/9002/cancel/` | `200`, поле `seat` равно `null`, место 1B освобождено |
| Проверить места после изменений | `GET /api/airport/analytics/flights/DEMO-101/free-seats/` | `200`, 1B доступно, 1C занято |

Для входа выполните `POST /api/airport/auth/token/login/` с подставленными учебными данными. Скопируйте `auth_token` и в **Authorize** укажите `Token <полученное значение>`. Вызовите `GET /api/airport/auth/users/me/`, затем `POST /api/airport/auth/token/logout/`. Ожидаются `200` и `204`. Повторный запрос профиля с прежним токеном вернёт `401`. Очистите токен в Authorize перед возвращением к анонимным запросам.

Для сброса пароля или имени берите UID и токен из письма в консоли запущенного Django и вставляйте их в соответствующий запрос подтверждения. Отправка писем активации в конфигурации лабораторной отключена. Смену или удаление профиля выполняйте после основной демонстрации, поскольку они меняют данные для примера входа.

## Повторная демонстрация

Повторное заполнение базы в исходном состоянии сохраняет записи и их ключи. Операции записи меняют состояние: повторная регистрация с тем же именем может вернуть `400`, а повторное удаление той же записи — `404`. Некоторые запасные записи используются как внешние ключи в примерах создания, поэтому удаляйте их после операций, которые на них ссылаются. Для полного прогона сначала подготовьте чистую учебную базу `lr3_airport_demo` и повторите миграции и заполнение. Существующую учебную базу с нужными результатами можно сохранить под другим именем перед созданием новой.

## Справочник MkDocs

Из корня каталога студента выполните:

```powershell
poetry run mkdocs serve -f Lr3/laboratory_work_3/mkdocs.yml -a 127.0.0.1:8001
```

Откройте [справочник API и исходного кода](http://127.0.0.1:8001/). Страницы сгруппированы по ресурсам, операциям с билетами, аналитике и аутентификации. Исходники открываются по модулям в сворачиваемых блоках.

## Проверки

```powershell
poetry run mkdocs build --strict -f Lr3/laboratory_work_3/mkdocs.yml
poetry run python Lr3/laboratory_work_3/manage.py spectacular --file schema.yaml --validate --fail-on-warn
poetry run python Lr3/laboratory_work_3/manage.py test airport
poetry run ruff check Lr3/laboratory_work_3
```
