# Документация REST API

## 1. Аутентификация (Djoser)
* `POST /api/auth/users/` — Регистрация нового библиотекаря.
* `POST /api/auth/token/login/` — Получение токена авторизации (`Authorization: Token <key>`).
* `POST /api/auth/token/logout/` — Удаление токена.
* `GET /api/auth/users/me/` — Просмотр информации о текущем пользователе.

## 2. Читальные залы (`/api/library/rooms/`)
* `GET /api/library/rooms/` — Список всех залов, их вместимость и текущая загруженность.
* `POST /api/library/rooms/` — Создание нового зала.

## 3. Фонд книг (`/api/library/books/`)
* `GET /api/library/books/` — Список книг с распределением экземпляров по залам.
* `POST /api/library/books/accept/` — Прием книги в фонд библиотеки.
* `POST /api/library/books/{id}/write-off/` — Списание экземпляров или всей книги.
* `PATCH /api/library/books/{id}/reclassify/` — Изменение шифра книги при переклассификации.
* `POST /api/library/books/{id}/transfer-hall/` — Перерегистрация экземпляров книги в другой зал.

## 4. Читатели (`/api/library/readers/`)
* `POST /api/library/readers/` — Запись нового читателя в библиотеку.
* `PATCH /api/library/readers/{id}/change-hall/` — Перевод читателя в другой зал.
* `POST /api/library/readers/{id}/reregister/` — Перерегистрация читателя (смена номера читательского билета).
* `POST /api/library/readers/{id}/unsubscribe/` — Выписка читателя из библиотеки.
* `POST /api/library/readers/expel-overdue/` — Массовое исключение читателей, не проходивших перерегистрацию более 1 года.
* `GET /api/library/readers/{id}/assigned-books/` — Список книг, закрепленных за конкретным читателем.

## 5. Выдача книг (`/api/library/loans/`)
* `POST /api/library/loans/` — Закрепление книги за читателем.
* `POST /api/library/loans/{id}/return-book/` — Фиксация возврата книги в зал.

## 6. Аналитика и отчетность
* `GET /api/library/analytics/` — Сводка: должники (> 1 мес.), держатели редких книг (<= 2 экз.), число читателей младше 20 лет, процентное соотношение по образованию и ученым степеням.
* `GET /api/library/reports/monthly/?year=2026&month=11` — Ежемесячный отчет: динамика книг и читателей по дням в каждом зале и в библиотеке в целом, а также число новых читателей за месяц.