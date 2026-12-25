# Лабораторная работа №3. Серверная часть ИС «Библиотека» (DRF)

**Вариант 2 — Библиотека.** Реализация REST API средствами Django, Django REST Framework, Djoser и PostgreSQL.

---

## 1. Модель данных

Схема базы данных спроектирована с разделением учётной записи пользователя веб-системы (`User`) и читательского билета (`ReaderCard`), а также с хранением истории регистраций (`LibraryMembership`), закреплений за читальным залом (`HallAssignment`) и движений книжного фонда (`StockMovement`). Это позволяет строить точный месячный отчёт на прошлые даты без потери истории.

```mermaid
erDiagram
    User ||--o| ReaderCard : "1:1 (читательский билет)"
    ReaderCard ||--o{ LibraryMembership : "периоды регистрации"
    LibraryMembership ||--o{ HallAssignment : "закрепления за залом"
    ReadingHall ||--o{ HallAssignment : "читатели зала"
    Book ||--o{ BookCopy : "физические экземпляры"
    BookCopy ||--o{ StockMovement : "движения фонда"
    ReadingHall ||--o{ StockMovement : "from_hall / to_hall"
    BookCopy ||--o{ BookLoan : "выдачи экземпляра"
    ReaderCard ||--o{ BookLoan : "выдачи читателю"
    ReadingHall ||--o{ BookLoan : "зал выдачи"
```

### Основные ограничения целостности (на уровне БД)

- `ReadingHall`: уникальный `number`, `capacity > 0` (`CheckConstraint`).
- `Book`: уникальный `cipher` (можно менять при переклассификации без поломки связей по `id`).
- `ReaderCard`: связь `OneToOneField` с `User`, уникальные `ticket_number` и `passport_number`.
- `LibraryMembership`: частичный `UniqueConstraint(fields=["reader"], condition=Q(closed_at__isnull=True))` — не более одной действующей регистрации на читателя.
- `HallAssignment`: частичный `UniqueConstraint(fields=["membership"], condition=Q(ended_at__isnull=True))` — в рамках активной регистрации всегда один зал.
- `StockMovement`: `CheckConstraint` запрещает одновременно пустые `from_hall` и `to_hall`, а также перевод в тот же самый зал (`from_hall != to_hall`).
- `BookLoan`: частичный `UniqueConstraint(fields=["copy"], condition=Q(closed_at__isnull=True))` — не более одной открытой выдачи на экземпляр.

---

## 2. Эндпоинты REST API

### Аутентификация и профиль (Djoser)

| Метод | URL | Назначение |
|---|---|---|
| `POST` | `/auth/users/` | Регистрация нового пользователя |
| `POST` | `/auth/token/login/` | Получение токена (`Authorization: Token <key>`) |
| `POST` | `/auth/token/logout/` | Удаление токена (выход) |
| `GET / PATCH` | `/auth/users/me/` | Просмотр и редактирование профиля текущего пользователя (включая привязанный билет) |

### Основные ресурсы, вложенные GET и бизнес-операции

| Метод | URL | Назначение |
|---|---|---|
| `GET / POST / PATCH / DELETE` | `/api/halls/`, `/api/halls/{id}/` | CRUD читальных залов |
| `GET` | `/api/halls/{id}/readers/` | **Вложенный GET (1:N):** зал и список текущих закреплённых читателей |
| `GET / POST / PATCH / DELETE` | `/api/books/`, `/api/books/{id}/` | CRUD изданий (поиск, фильтрация по разделу/году) |
| `GET` | `/api/books/{id}/halls/` | **Вложенный GET (M:N):** книга, залы с её экземплярами и количество |
| `GET` | `/api/copies/` | Список физических экземпляров с текущим залом и статусом (`in_hall` / `on_loan` / `written_off`) |
| `POST` | `/api/copies/receive/` | Приём нового экземпляра книги в зал |
| `POST` | `/api/copies/{id}/transfer/` | Перевод экземпляра между залами |
| `POST` | `/api/copies/{id}/write-off/` | Списание экземпляра из фонда |
| `GET` | `/api/movements/` | Журнал движений фонда |
| `GET / PATCH` | `/api/readers/`, `/api/readers/{id}/` | Реестр читательских билетов и их истории |
| `POST` | `/api/readers/enroll/` | Запись нового читателя (пользователь + билет + регистрация + зал) |
| `POST` | `/api/readers/{id}/renew/` | Перерегистрация читателя (обновление даты и при необходимости номера билета) |
| `POST` | `/api/readers/{id}/transfer-hall/` | Перевод читателя в другой читальный зал |
| `POST` | `/api/readers/{id}/exclude/` | Исключение читателя (закрытие закрепления и регистрации) |
| `POST` | `/api/readers/exclude-overdue/` | Исключение читателей, записанных > 1 года назад без перерегистрации |
| `GET` | `/api/loans/` | Журнал выдач (библиотекарь видит все, читатель — только свои) |
| `POST` | `/api/loans/issue/` | Выдача доступного экземпляра читателю из фонда его зала |
| `POST` | `/api/loans/{id}/return/` | Оформление возврата (`RETURNED`) |
| `POST` | `/api/loans/{id}/mark-lost/` | Фиксация утраты (`LOST`) и автоматическое списание экземпляра в одной транзакции |

### Аналитические выборки (5 запросов варианта 2) и месячный отчёт

| Метод | URL | Вопрос из задания |
|---|---|---|
| `GET` | `/api/reports/reader-books/?reader_id=<id>` | Какие книги закреплены за заданным читателем? |
| `GET` | `/api/reports/overdue-readers/` | Кто из читателей взял книгу более месяца тому назад? |
| `GET` | `/api/reports/rare-book-holders/` | За кем закреплены книги, число экземпляров которых в библиотеке ≤ 2? |
| `GET` | `/api/reports/under-20/` | Сколько в библиотеке читателей младше 20 лет? |
| `GET` | `/api/reports/education-stats/` | Процент читателей по образованию (начальное, среднее, высшее) и отдельно доля с учёной степенью |
| `GET` | `/api/reports/monthly/?year=2026&month=12` | Месячный отчёт: число книг и читателей на каждый день по каждому залу и итого, плюс число новых записей за месяц по залам |

### Автодокументация OpenAPI

- Swagger UI: `/api/docs/`
- ReDoc: `/api/redoc/`
- Схема OpenAPI: `/api/schema/`

---

## 3. Ключевые архитектурные решения

1. **Тонкие контроллеры и слой сервисов (`library/services.py`):** все транзакционные операции (`@transaction.atomic`) и аналитические расчёты вынесены в `services.py`, а `views.py` отвечает только за HTTP, права доступа (`IsLibrarian`, `IsLibrarianOrReadOnly`) и сериализацию.
2. **Атомарная фиксация утраты:** при вызове `POST /api/loans/{id}/mark-lost/` в одной транзакции закрывается выдача с причиной `LOST` и создаётся движение списания (`StockMovement` с `to_hall=None`).
3. **Готовность к ЛР4:** подключён `django-cors-headers` и настроен список `CORS_ALLOWED_ORIGINS` для клиентского приложения на Vue 3.
4. **Автотесты и сидинг:** команда `python manage.py seed` заполняет БД воспроизводимым набором залов, книг, экземпляров, читателей и выдач (включая просроченные и редкие книги), а `library/tests.py` проверяет Djoser-авторизацию, права, все операции жизненного цикла, вложенные GET, 5 аналитических запросов и месячный отчёт.
