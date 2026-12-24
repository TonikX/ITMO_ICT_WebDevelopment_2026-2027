# Информационная система библиотеки (Backend API)

Серверная часть программной системы для работников библиотеки, реализованная на базе Django, Django REST Framework (DRF), Djoser и PostgreSQL.

> Подробная пошаговая инструкция по локальному запуску — в отдельном файле [`RUN.md`](RUN.md).

## Читальный зал

[Модель ReadingRoom](library/models.py#L5) хранит уникальный номер зала (`number`), название (`name`) и вместимость в людях (`capacity`). Зал можно создать через [API залов](docs/api.md) до поступления первой книги.

Например, запрос `POST /api/library/rooms/` с телом `{"number": 12, "name": "Периодика", "capacity": 40}` создаёт зал на 40 мест. При приёме книг в поле `reading_room_id` передайте полученный `id` зала. В записи распределения экземпляров `BookHallAllocation` хранится ссылка на зал и количество экземпляров книги.

## Функциональные возможности

- Управление фондом книг: прием новых книг в библиотеку, списание старых или утерянных экземпляров, переклассификация (изменение шифра), перерегистрация экземпляров между читальными залами.
- Учет читателей: запись новых читателей, привязка и перевод между залами, перерегистрация (обновление номера читательского билета), выписка и автоматическое исключение читателей, не проходивших перерегистрацию более 1 года.
- Читальные залы: учет номеров, названий, вместимости и текущей загруженности залов.
- Выдача и возврат книг: закрепление книг за читателями с фиксацией даты выдачи и возврата.
- Аналитика и отчетность:
    - просмотр книг, закрепленных за конкретным читателем;
    - поиск должников, взявших книгу более месяца назад;
    - поиск читателей с редкими книгами (общее число экземпляров <= 2);
    - подсчет количества читателей младше 20 лет;
    - статистика в процентном соотношении по уровню образования и наличию ученой степени;
    - формирование ежемесячного отчета по дням (количество книг и читателей в каждом зале и в библиотеке в целом, а также число новых читателей за месяц).
- Авторизация: регистрация, вход и выход по токенам через Djoser.
- Документация: документация API на базе MkDocs (каталог `docs/`).

## Требования к окружению

- Python 3.10+ (проект проверен на Python 3.15 и Django 5.2)
- PostgreSQL 12+ **или** Docker с docker-compose
- pip / virtualenv

## Пошаговая инструкция по запуску

1. Перейти в каталог проекта и создать виртуальное окружение

```
cd students/K3340/Mitrofanova_Polina/lab3

python -m venv .venv

# Активация виртуального окружения (macOS / Linux):
source .venv/bin/activate

# Windows:
# .venv\Scripts\activate
```

2. Установить зависимости

```
pip install -r requirements.txt
```

3. Настроить базу данных PostgreSQL

Вариант A — локальный PostgreSQL (порт по умолчанию 5432):

```
CREATE DATABASE library_db;
CREATE USER postgres WITH PASSWORD 'your_password';
ALTER ROLE postgres SET client_encoding TO 'utf8';
ALTER ROLE postgres SET default_transaction_isolation TO 'read committed';
ALTER ROLE postgres SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE library_db TO postgres;
```

Вариант B — PostgreSQL в Docker (порт на хосте 5433):

```
docker compose up -d db
```

4. (При необходимости) переопределить параметры подключения переменными окружения:

| Переменная | Значение по умолчанию | Комментарий |
| --- | --- | --- |
| `DB_NAME` | `library_db` | имя базы |
| `DB_USER` | `postgres` | пользователь |
| `DB_PASSWORD` | `your_password` | пароль |
| `DB_HOST` | `localhost` | хост |
| `DB_PORT` | `5432` | для docker-compose укажите `5433` |
| `DJANGO_SECRET_KEY` | встроенный dev-ключ | задайте свой в production |
| `DJANGO_DEBUG` | `1` | `0` для production |
| `DJANGO_ALLOWED_HOSTS` | `127.0.0.1,localhost` | через запятую |

Пример запуска с базой из docker-compose:

```
DB_PORT=5433 python manage.py migrate
```

5. Применить миграции и создать администратора

```
python manage.py migrate
python manage.py createsuperuser
```

6. Запустить сервер

```
python manage.py runserver
```

После запуска API доступно по адресу: http://127.0.0.1:8000/api/

Панель администратора «Библиотека имени Д. Кузнецова»: http://127.0.0.1:8000/admin/

7. Запуск документации MkDocs

В отдельном терминале (с активированным виртуальным окружением):

```
mkdocs serve -a 127.0.0.1:8001
```

Документация откроется по адресу: http://127.0.0.1:8001/

## Быстрая проверка работы API

- Регистрация пользователя (библиотекаря):

```
POST http://127.0.0.1:8000/api/auth/users/
{
  "username": "librarian",
  "password": "StrongPassword123!",
  "re_password": "StrongPassword123!"
}
```

- Получение токена авторизации:

```
POST http://127.0.0.1:8000/api/auth/token/login/
{
  "username": "librarian",
  "password": "StrongPassword123!"
}
```

- Использование токена в запросах — заголовок:

```
Authorization: Token <полученный_токен>
```

- Выход (удаление токена):

```
POST http://127.0.0.1:8000/api/auth/token/logout/
```

## Основные эндпоинты

Аутентификация (Djoser):

- `POST /api/auth/users/` — регистрация
- `POST /api/auth/token/login/` — получение токена
- `POST /api/auth/token/logout/` — выход
- `GET /api/auth/users/me/` — данные текущего пользователя

Библиотека (требуется авторизация):

- `/api/library/rooms/` — читальные залы (CRUD)
- `/api/library/books/` — каталог книг (CRUD)
- `POST /api/library/books/accept/` — прием книги в фонд
- `POST /api/library/books/{id}/write-off/` — списание экземпляров
- `PATCH /api/library/books/{id}/reclassify/` — изменение шифра
- `POST /api/library/books/{id}/transfer-hall/` — перенос экземпляров между залами
- `/api/library/readers/` — читатели (CRUD)
- `PATCH /api/library/readers/{id}/change-hall/` — перевод читателя в другой зал
- `POST /api/library/readers/{id}/reregister/` — перерегистрация читателя
- `POST /api/library/readers/{id}/unsubscribe/` — выписка читателя
- `POST /api/library/readers/expel-overdue/` — массовое исключение задолжавших перерегистрацию
- `GET /api/library/readers/{id}/assigned-books/` — книги, закрепленные за читателем
- `/api/library/loans/` — выдачи книг (CRUD)
- `POST /api/library/loans/{id}/return-book/` — возврат книги
- `GET /api/library/analytics/` — аналитические запросы библиотекаря
- `GET /api/library/reports/monthly/?year=2026&month=11` — отчет за месяц

Полное описание запросов и ответов — в [`docs/api.md`](docs/api.md).
