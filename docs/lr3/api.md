# REST API

Базовый адрес: `http://127.0.0.1:8000`. Запросы к `/api/` требуют токен либо вход в DRF через сессию **сотрудника** (`is_staff` или `is_superuser`). Обычный читатель использует HTML-кабинет `/my/`; служебный API ему недоступен. Тела POST/PATCH/PUT — JSON. Все даты в формате ISO 8601. В примерах ID соответствуют новой базе после `seed_demo`; в другой базе смотрите фактические ID через GET.

## Справочники и CRUD

`{id}` — первичный ключ объекта. Для каждого из пяти справочников методы GET и POST работают на коллекции, а GET, PUT, PATCH, DELETE — на URL отдельного объекта. Для PUT указываются все обязательные редактируемые поля; для PATCH — только изменяемые.

| Метод | URL | Параметры / JSON | Успешный ответ |
|---|---|---|---|
| GET | `/api/` | — | 200, ссылки на ресурсы |
| GET | `/api/halls/` | — | 200, массив Hall |
| POST | `/api/halls/` | hall_number, hall_name, capacity | 201, Hall |
| GET | `/api/halls/{id}/` | id | 200, Hall |
| PUT, PATCH | `/api/halls/{id}/` | id; hall_number, hall_name, capacity | 200, Hall |
| DELETE | `/api/halls/{id}/` | id | 204, без тела |
| GET | `/api/authors/` | — | 200, массив Author |
| POST | `/api/authors/` | full_name | 201, Author |
| GET | `/api/authors/{id}/` | id | 200, Author |
| PUT, PATCH | `/api/authors/{id}/` | id; full_name | 200, Author |
| DELETE | `/api/authors/{id}/` | id | 204, без тела |
| GET | `/api/books/` | — | 200, массив Book с authors и total_copies |
| POST | `/api/books/` | book_cipher, title, publisher, publication_year, section | 201, Book с authors и total_copies |
| GET | `/api/books/{id}/` | id | 200, Book с authors и total_copies |
| PUT, PATCH | `/api/books/{id}/` | id; book_cipher, title, publisher, publication_year, section | 200, Book с authors и total_copies |
| DELETE | `/api/books/{id}/` | id | 204, без тела |
| GET | `/api/book-authors/` | — | 200, массив BookAuthor с author_info |
| POST | `/api/book-authors/` | book, author, author_order (необяз.) | 201, BookAuthor с author_info |
| GET | `/api/book-authors/{id}/` | id | 200, BookAuthor с author_info |
| PUT, PATCH | `/api/book-authors/{id}/` | id; book, author, author_order (необяз.) | 200, BookAuthor с author_info |
| DELETE | `/api/book-authors/{id}/` | id | 204, без тела |
| GET | `/api/readers/` | — | 200, массив Reader с periods и is_registered |
| POST | `/api/readers/` | card_number, full_name, passport_number, birth_date, address, phone, education, has_degree (необяз.); hall_id при создании | 201, Reader с periods и is_registered |
| GET | `/api/readers/{id}/` | id | 200, Reader с periods и is_registered |
| PUT, PATCH | `/api/readers/{id}/` | id; поля профиля, кроме номера билета и зала | 200, Reader с periods и is_registered |
| DELETE | `/api/readers/{id}/` | id | 204, без тела (выписка) |

## Журналы, дополнительные операции и аналитика

| Метод | URL | Параметры / JSON | Успешный ответ |
|---|---|---|---|
| GET | `/api/periods/` | — | 200, массив периодов с hall_info |
| GET | `/api/periods/{id}/` | id | 200, период |
| GET | `/api/movements/` | — | 200, массив движений |
| GET | `/api/movements/{id}/` | id | 200, движение |
| POST | `/api/movements/` | book, event_type, quantity; from_hall/to_hall по типу; writeoff_reason для списания | 201, движение |
| GET | `/api/loans/` | — | 200, массив выдач |
| GET | `/api/loans/{id}/` | id | 200, выдача с book_info и reader_name |
| POST | `/api/loans/` | book, reader, hall | 201, выдача |
| POST | `/api/loans/{id}/close/` | reason: returned или lost | 200, закрытая выдача |
| GET | `/api/halls/{id}/readers/` | id | 200, массив активных читателей зала |
| GET | `/api/books/{id}/stock/` | id | 200, массив hall_id, hall_name, copies, available |
| GET | `/api/readers/{id}/books/` | id | 200, незакрытые выдачи читателя |
| GET | `/api/readers/active/` | — | 200, массив действующих читателей |
| POST | `/api/readers/{id}/register/` | hall_id | 200, читатель |
| POST | `/api/readers/{id}/transfer/` | hall_id | 200, читатель |
| POST | `/api/readers/{id}/confirm/` | card_number (необяз.) | 200, читатель |
| POST | `/api/readers/exclude-expired/` | {} | 200, объект excluded (массив ID) |
| GET | `/api/analytics/overdue/` | — | 200, массив просроченных выдач |
| GET | `/api/analytics/rare-books/` | — | 200, массив выдач редких книг |
| GET | `/api/analytics/under-20/` | — | 200, объект count |
| GET | `/api/analytics/education/` | — | 200, total и percentages |
| GET | `/api/reports/monthly/` | year (1900–9998), month (1–12) | 200, year, month, daily, new_readers |

Журналы не поддерживают прямые PUT, PATCH и DELETE. Изменения проводятся через бизнес-операции. Читатель не может обращаться к служебному API.

## Авторизация Djoser

| Метод | URL | JSON | Успешный ответ |
|---|---|---|---|
| POST | `/auth/users/` | username, password; email при необходимости | 201, id, username, email |
| POST | `/auth/token/login/` | username, password | 200, auth_token |
| GET | `/auth/users/me/` | — | 200, текущий пользователь |
| POST | `/auth/token/logout/` | —; заголовок Authorization | 204, без тела |

Подключены стандартные URL Djoser. Помимо используемых в проекте операций, пакет предоставляет служебные маршруты для управления аккаунтами, смены и восстановления паролей. Почтовое восстановление отдельно не настроено; см. [документацию Djoser](https://djoser.readthedocs.io/en/latest/base_endpoints.html). Формы сессионного входа и выхода доступны в `/api-auth/login/` и `/api-auth/logout/`.

## Примеры запросов и ответов

Примеры JSON ниже показывают структуру ответа, а не фактический результат выполнения. ID и значения зависят от локальной базы. Токен и пароль подставляются локально.

```bash
curl -X POST http://127.0.0.1:8000/auth/token/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"ВАШ_ЛОГИН","password":"ВАШ_ПАРОЛЬ"}'
```

```json
{"auth_token": "ВАШ_ТОКЕН"}
```

```bash
curl http://127.0.0.1:8000/api/books/1/stock/ \
  -H 'Authorization: Token ВАШ_ТОКЕН'
```

```json
[
  {"hall_id": 1, "hall_name": "Основной зал", "copies": 5, "available": 4}
]
```

```bash
curl -X POST http://127.0.0.1:8000/api/loans/ \
  -H 'Authorization: Token ВАШ_ТОКЕН' \
  -H 'Content-Type: application/json' \
  -d '{"book":1,"reader":1,"hall":1}'
```

При наличии свободной книги и активной регистрации сервер вернёт 201 и объект Loan: `loan_id`, `book`, `reader`, `hall`, `issued_at`, `closed_at`, `close_reason`, вложенные `book_info` и `reader_name`. Если книга недоступна, вернётся 400.

```bash
curl 'http://127.0.0.1:8000/api/reports/monthly/?year=2026&month=11' \
  -H 'Authorization: Token ВАШ_ТОКЕН'
```

`daily` содержит запись на каждый день: `date`, `halls` (по залам: `hall_id`, `hall_name`, `books`, `readers`), `total` (books, readers). `new_readers` содержит `halls` с полем `count` и `total` — число новых читателей за месяц.

## Примеры тел запросов

| URL и метод | Тело |
|---|---|
| POST `/api/halls/` | `{"hall_number":99,"hall_name":"Новый зал","capacity":30}` |
| POST `/api/authors/` | `{"full_name":"Новый автор"}` |
| POST `/api/books/` | `{"book_cipher":"TEST-001","title":"Новая книга","publisher":"Учебное","publication_year":2024,"section":"Наука"}` |
| POST `/api/book-authors/` | `{"book":1,"author":2,"author_order":2}` |
| PATCH `/api/books/1/` | `{"book_cipher":"TEST-002"}` |
| POST `/api/readers/` | `{"card_number":"DEMO-5","full_name":"Тестовый Читатель","passport_number":"EXAMPLE-5","birth_date":"2007-05-01","address":"Учебный адрес","phone":"0000000000","education":"secondary","has_degree":false,"hall_id":1}` |

## Примеры бизнес-операций

| Метод | URL | Пример тела |
|---|---|---|
| POST | `/api/readers/1/transfer/` | `{"hall_id":2}` |
| POST | `/api/readers/1/confirm/` | `{"card_number":"NEW-1"}` или `{}` |
| DELETE | `/api/readers/1/` | Без тела; после закрытия выдач |
| POST | `/api/readers/1/register/` | `{"hall_id":1}` (повторная запись после выписки) |
| POST | `/api/readers/exclude-expired/` | `{}` |
| POST | `/api/movements/` | `{"book":1,"to_hall":1,"quantity":3,"event_type":"receive"}` |
| POST | `/api/movements/` | `{"book":1,"from_hall":1,"to_hall":2,"quantity":1,"event_type":"transfer"}` |
| POST | `/api/movements/` | `{"book":1,"from_hall":1,"quantity":1,"event_type":"writeoff","writeoff_reason":"Износ"}` |
| POST | `/api/loans/` | `{"book":1,"reader":1,"hall":1}` |
| POST | `/api/loans/1/close/` | `{"reason":"returned"}` или `{"reason":"lost"}` |

Примеры независимы; выполняя их последовательно, учитывайте изменившееся состояние (например, перевод читателя изменит зал, из которого ему можно выдать книгу).

Степень считается отдельным признаком; проценты всех четырёх категорий не обязательно дают 100%. Отчёт вычисляет состояние фонда и регистрации на конец каждого календарного дня. Для будущих дней текущего месяца это расчёт по уже имеющимся событиям, а не наблюдение из будущего. Новые записи — уникальные читатели с причиной `register` за месяц (переводы не считаются); общий итог уникален по библиотеке.

## HTTP-коды

200 — успешное чтение/изменение; 201 — создание; 204 — удаление/выписка; 400 — неверные данные/нарушение бизнес-правил; 401 — нет токена; 403 — нет прав; 404 — запись не найдена; 405 — метод не поддерживается.
