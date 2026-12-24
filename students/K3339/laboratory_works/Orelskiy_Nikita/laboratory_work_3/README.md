# ЛР3. Журнал восхождений

Орельский Никита Сергеевич, K3339, Web 2.4. Вариант 15 «Альпинистский клуб».

Я храню историю восхождений в PostgreSQL. В Django 3.2.25 описал клубы, отделения, альпинистов, горы, выходы и участие в них. Вход и регистрацию подключил через Djoser. Запросы клиента обрабатывает Django REST Framework.

## Запуск

[Отчет по ЛР3](https://nikitaorela.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr3/report/) и [справочник методов API](https://nikitaorela.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr3/api/)

Для запуска сервера нужны Python 3.10, uv и пустая база PostgreSQL. В каталоге с `manage.py` укажите в окружении параметры базы `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` и `POSTGRES_PORT`. Задайте случайный ключ `DJANGO_SECRET_KEY`. Для учебных записей задайте разные пароли через `CLUB_ADMIN_PASSWORD` и `CLUB_MEMBER_PASSWORD`.

```bash
uv sync --frozen
uv run --frozen python manage.py migrate
uv run --frozen python manage.py seed_demo
uv run --frozen python manage.py runserver 127.0.0.1:8015
```

Команда `seed_demo` создает администратора `admin` и пользователя `climber`. Мария Соколова связана с аккаунтом `climber`. Если уже есть хотя бы один пользователь, клуб или вершина, команда пропускает заполнение.

[Начальная страница API](http://127.0.0.1:8015/api/) возвращает адреса основных запросов. Все даты в журнале относятся к московскому времени.

## Как проверить API

1. Отправьте логин `username` и пароль `password` в теле JSON через `POST /api/auth/token/login/`. Скопируйте значение `auth_token`. В последующих запросах передавайте заголовок `Authorization` со значением `Token`, пробелом и полученным токеном.
2. Выполните `GET /api/auth/users/me/`. Для администратора поле `is_staff` равно `true`. У Марии есть номер карточки в поле `climber`.
3. Найдите Эльбрус в `GET /api/mountains/`. Подставьте его номер в `GET /api/mountains/{id}/`. В массиве `ascents` находятся выходы отделений «Ветер» и «Высота». В `GET /api/ascents/{id}/` по номеру выхода видны участники и личные результаты.
4. От имени администратора откройте `GET /api/report/?start=2026-07-01&end=2026-07-31`. В исходных данных на Казбек вышли 3 человека, на Эльбрус в первый раз вышли 4 человека, во второй раз 5. Итого 12 участий. В `GET /api/stats/mountains/` для Эльбруса указано 8 человек. Мария ходила оба раза.
5. Отправьте `POST /api/auth/token/logout/`. При повторном запросе профиля со старым токеном сервер вернет HTTP 401.

## Где находится код

| Файл | Что я в нем реализовал |
|---|---|
| `config/urls.py` | Маршруты API |
| `journal/models.py` | Таблицы и ограничения базы |
| `journal/serializers.py` | Проверку дат, состава и результатов, выдачу полей по роли |
| `journal/views.py` | Справочники, фильтры, старт, завершение и отмену |
| `journal/statistics.py` | Пять выборок и отчет за период |
| `journal/management/commands/seed_demo.py` | Начальное заполнение журнала |
| `journal/tests.py` | Проверку ответов сервера и ограничений базы |

## Тесты

В PostgreSQL для тестов пользователю требуется право создавать базы. Django создает отдельную тестовую базу и удаляет ее после прогона.

```bash
uv run --frozen python manage.py check
uv run --frozen python manage.py makemigrations --check --dry-run
uv run --frozen python manage.py test
uv run --frozen ruff check .
uv run --frozen ruff format --check .
```

Для быстрой проверки без PostgreSQL есть команда `CLUB_SQLITE=1 uv run --frozen python manage.py test`. По умолчанию сервер работает с PostgreSQL.
