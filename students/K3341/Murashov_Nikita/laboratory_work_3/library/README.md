# Приложение `library`

REST API для информационной системы управления библиотекой (учёт читальных залов, библиографических изданий, физических экземпляров, движений фонда, читательских билетов, выдач и аналитических отчётов).

## Структура модулей

| Файл | Назначение |
| --- | --- |
| `models.py` | 9 моделей предметной области и ограничения целостности на уровне БД (`CheckConstraint`, частичные `UniqueConstraint`, `on_delete=PROTECT`). |
| `services.py` | Транзакционная бизнес-логика (`@transaction.atomic`) и функции расчёта аналитических отчётов; не зависит от HTTP и DRF. |
| `serializers.py` | Сериализаторы DRF и Djoser: представление моделей, вложенные выборки (1:N, M:N) и сериализаторы входных данных для бизнес-действий. |
| `views.py` | `ModelViewSet`/`ReadOnlyModelViewSet` с кастомными `@action` для предметных операций и `APIView` для отчётных эндпоинтов с аннотациями `drf-spectacular`. |
| `permissions.py` | Ролевые права DRF: `IsLibrarian` (только библиотекарь) и `IsLibrarianOrReadOnly` (чтение всем авторизованным, запись библиотекарю). |
| `urls.py` | Регистрация ресурсов в `DefaultRouter` и маршруты `/api/reports/*`. |

## Модель данных (9 сущностей) и ограничения БД

История изменений хранится без физического удаления: для внешних ключей используется `on_delete=PROTECT`, а текущее состояние вычисляется по открытым периодам (`closed_at IS NULL` / `ended_at IS NULL`) или последнему движению фонда.

1. **`User`** (`AbstractUser`) — учётная запись с отчеством, телефоном и ролью (`librarian` / `reader`); свойство `is_librarian` включает также `is_staff` и `is_superuser`.
2. **`ReadingHall`** — читальный зал (`number` уникален; `CheckConstraint`: `capacity > 0`).
3. **`Book`** — библиографическое описание издания (`cipher` уникален), отделено от физических экземпляров.
4. **`ReaderCard`** — читательский билет, связан с `User` отношением `1:1`; уникальные `ticket_number` и `passport_number`, данные об образовании и учёной степени.
5. **`LibraryMembership`** — период регистрации читателя в библиотеке (`opened_at`, `last_renewed_at`, `closed_at`). Частичное ограничение `UniqueConstraint(fields=["reader"], condition=Q(closed_at__isnull=True))` допускает не более одной активной регистрации на читателя.
6. **`HallAssignment`** — период закрепления за читальным залом в рамках `LibraryMembership`. Частичное ограничение `UniqueConstraint(fields=["membership"], condition=Q(ended_at__isnull=True))` гарантирует ровно один текущий зал.
7. **`BookCopy`** — физический экземпляр `Book` с уникальным `inventory_number`.
8. **`StockMovement`** — неизменяемый журнал движений экземпляра: поступление (`from_hall=None, to_hall=H`), перевод (`from_hall=H1, to_hall=H2`), списание (`from_hall=H, to_hall=None`). Два `CheckConstraint` запрещают пустое движение (оба поля `None`) и перевод в тот же зал (`from_hall == to_hall`).
9. **`BookLoan`** — выдача экземпляра читателю из конкретного зала (`issued_at`, `closed_at`, `close_reason`: `RETURNED` / `LOST`). Частичное ограничение `UniqueConstraint(fields=["copy"], condition=Q(closed_at__isnull=True))` не даёт выдать один экземпляр одновременно двум читателям.

## Бизнес-операции (`services.py`)

Все изменяющие операции выполняются в `@transaction.atomic`, проверяют предметные инварианты и поднимают `django.core.exceptions.ValidationError` (преобразуется в HTTP `400` в `views.py`):

- **Фонд (`BookCopyViewSet`)**:
  - `POST /api/copies/receive/` (`receive_copy`) — создание `BookCopy` и первичного `StockMovement` (поступление в зал).
  - `POST /api/copies/{id}/transfer/` (`transfer_copy`) — перевод экземпляра между залами (запрещён для списанных и выданных на руки).
  - `POST /api/copies/{id}/write-off/` (`write_off_copy`) — списание экземпляра (запрещено при открытой выдаче, кроме сценария утраты).
- **Читатели (`ReaderCardViewSet`)**:
  - `POST /api/readers/enroll/` (`enroll_reader`) — создание (или привязка) `User`, `ReaderCard`, активной `LibraryMembership` и первого `HallAssignment`.
  - `POST /api/readers/{id}/renew/` (`renew_reader`) — перерегистрация с обновлением `last_renewed_at` и опциональной сменой `ticket_number`.
  - `POST /api/readers/{id}/transfer-hall/` (`transfer_reader_hall`) — закрытие текущего `HallAssignment` и открытие нового.
  - `POST /api/readers/{id}/exclude/` (`exclude_reader`) — закрытие текущего закрепления и регистрации с сохранением истории.
  - `POST /api/readers/exclude-overdue/` (`exclude_overdue_readers`) — массовое исключение читателей, записанных более 365 дней назад без перерегистрации.
- **Выдачи (`BookLoanViewSet`)**:
  - `POST /api/loans/issue/` (`issue_loan`) — выдача свободного экземпляра при совпадении текущего зала экземпляра и зала читателя.
  - `POST /api/loans/{id}/return/` (`return_loan`) — закрытие выдачи с причиной `RETURNED`.
  - `POST /api/loans/{id}/mark-lost/` (`mark_loan_lost`) — атомарное закрытие выдачи (`LOST`) и списание экземпляра.

## Вложенные выборки и отчётные эндпоинты

- **Вложенные GET**:
  - `GET /api/halls/{id}/readers/` — зал и список текущих закреплённых читателей (`1:N`).
  - `GET /api/books/{id}/halls/` — издание и распределение активных/доступных экземпляров по залам (`M:N`).
- **Аналитические отчёты** (`/api/reports/...`):
  - `GET /api/reports/reader-books/[?reader_id=<id>]` — книги на руках у читателя (доступно читателю для собственного билета и библиотекарю для любого).
  - `GET /api/reports/overdue-readers/` — открытые выдачи сроком более одного календарного месяца.
  - `GET /api/reports/rare-book-holders/` — держатели книг, у которых в фонде осталось не более 2 активных экземпляров.
  - `GET /api/reports/under-20/` — число и список действующих читателей младше 20 лет.
  - `GET /api/reports/education-stats/` — процентное распределение активных читателей по образованию и доля имеющих учёную степень.
  - `GET /api/reports/monthly/?year=YYYY&month=M` — ежедневные снимки числа экземпляров и читателей по залам и итого, а также статистика новых записей за месяц.
