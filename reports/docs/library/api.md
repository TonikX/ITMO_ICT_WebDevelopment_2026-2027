# Документация REST API

Базовый URL: `http://127.0.0.1:8000/api/`

Все эндпоинты библиотеки требуют авторизации. Передавайте токен в заголовке:

```
Authorization: Token <auth_token>
```

Формат ошибок: `{"error": "текст ошибки"}` или стандартный ответ DRF с кодом `400`.

## 1. Аутентификация (Djoser)

* `POST /api/auth/users/` — Регистрация нового пользователя.

```json
{
  "username": "librarian",
  "password": "StrongPassword123!",
  "re_password": "StrongPassword123!"
}
```

* `POST /api/auth/token/login/` — Получение токена авторизации.

```json
{ "username": "librarian", "password": "StrongPassword123!" }
```

Ответ: `{ "auth_token": "..." }`

* `POST /api/auth/token/logout/` — Удаление токена текущего пользователя (код `204`).
* `GET /api/auth/users/me/` — Просмотр информации о текущем пользователе.

## 2. Читальные залы (`/api/library/rooms/`)

* `GET /api/library/rooms/` — Список всех залов, их вместимость и текущая загруженность (`current_readers_count`).
* `POST /api/library/rooms/` — Создание нового зала.

```json
{ "number": 1, "name": "Зал №1", "capacity": 30 }
```

* `GET /api/library/rooms/{id}/`, `PUT/PATCH /api/library/rooms/{id}/`, `DELETE /api/library/rooms/{id}/` — чтение, изменение и удаление зала.

## 3. Фонд книг (`/api/library/books/`)

* `GET /api/library/books/` — Список книг с распределением экземпляров по залам (`allocations`) и общим числом экземпляров (`total_copies`).
* `POST /api/library/books/accept/` — Прием книги в фонд библиотеки. Если книга с таким шифром уже есть — экземпляры добавляются к существующей записи.

```json
{
  "cipher": "AB-1",
  "title": "Война и мир",
  "authors": "Л. Н. Толстой",
  "publisher": "Эксмо",
  "publication_year": 2010,
  "section": "Классика",
  "reading_room_id": 1,
  "copies_count": 3
}
```

* `POST /api/library/books/{id}/write-off/` — Списание экземпляров или всей книги (если экземпляров не осталось, проставляется дата списания).

```json
{ "reading_room_id": 1, "copies_count": 1 }
```

* `PATCH /api/library/books/{id}/reclassify/` — Изменение шифра книги при переклассификации.

```json
{ "cipher": "AB-2", "section": "Современная проза" }
```

* `POST /api/library/books/{id}/transfer-hall/` — Перерегистрация экземпляров книги в другой зал (залы должны различаться).

```json
{ "from_reading_room_id": 1, "to_reading_room_id": 2, "copies_count": 1 }
```

## 4. Читатели (`/api/library/readers/`)

* `POST /api/library/readers/` — Запись нового читателя в библиотеку.

```json
{
  "ticket_number": "T-1",
  "full_name": "Иванов Иван Иванович",
  "passport_number": "1234 567890",
  "birth_date": "2005-05-05",
  "address": "г. Москва",
  "phone": "+7 900 000-00-00",
  "education": "higher",
  "has_academic_degree": false,
  "reading_room": 1
}
```

* `PATCH /api/library/readers/{id}/change-hall/` — Перевод читателя в другой зал (проверяется вместимость зала).

```json
{ "reading_room_id": 2 }
```

* `POST /api/library/readers/{id}/reregister/` — Перерегистрация читателя (смена номера читательского билета, обновление даты).

```json
{ "ticket_number": "T-2" }
```

* `POST /api/library/readers/{id}/unsubscribe/` — Выписка читателя из библиотеки.
* `POST /api/library/readers/expel-overdue/` — Массовое исключение читателей, не проходивших перерегистрацию более 1 года. Ответ: `{"expelled_count": N}`.
* `GET /api/library/readers/{id}/assigned-books/` — Список книг, закрепленных за конкретным читателем.

## 5. Выдача книг (`/api/library/loans/`)

* `GET /api/library/loans/` — Список выдач.
* `POST /api/library/loans/` — Закрепление книги за читателем.

```json
{ "book": 1, "reader": 1, "reading_room": 1 }
```

* `POST /api/library/loans/{id}/return-book/` — Фиксация возврата книги (повторный возврат возвращает `400`).

## 6. Аналитика и отчетность

* `GET /api/library/analytics/` — Сводка:
    * `readers_holding_book_over_month` — читатели, держащие книгу более месяца;
    * `readers_holding_rare_books_lte_2` — читатели, за которыми закреплены книги с общим числом экземпляров `<= 2`;
    * `readers_under_20_count` — число активных читателей младше 20 лет;
    * `education_and_degree_percentages` — процентное соотношение по образованию и ученой степени.

* `GET /api/library/reports/monthly/?year=2026&month=11` — Ежемесячный отчет: динамика книг и читателей по дням в каждом зале и в библиотеке в целом, а также число новых читателей за месяц. При некорректных `year`/`month` возвращается `400`.
