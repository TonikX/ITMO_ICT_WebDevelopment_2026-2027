# Модель данных

Сохранены восемь сущностей из предоставленного проекта БД. Учет экземпляров количественный, без отдельных инвентарных номеров.

| Модель | Атрибуты | Назначение |
|---|---|---|
| Hall | hall_id (PK), hall_number (UK), hall_name, capacity | Читальные залы |
| Author | author_id (PK), full_name | Авторы |
| Book | book_id (PK), book_cipher (UK), title, publisher, publication_year, section | Издания |
| BookAuthor | id (PK), book_id, author_id (FK), author_order | Связь книг с авторами |
| Reader | reader_id (PK), user_id (FK, UK, nullable), card_number (UK), full_name, passport_number (UK), birth_date, address, phone, education, has_degree, last_confirmed_at | Читатели |
| ReaderHallPeriod | period_id (PK), reader_id, hall_id (FK), start_at, end_at, start_reason, end_reason | История закреплений |
| StockMovement | movement_id (PK), book_id, from_hall_id, to_hall_id (FK), quantity, event_type, event_at, writeoff_reason | История фонда |
| Loan | loan_id (PK), book_id, reader_id, hall_id (FK), issued_at, closed_at, close_reason | История выдач |

`Book.authors` — виртуальное поле ManyToManyField с `through='BookAuthor'`; дополнительной таблицы не создаёт. В исходной схеме BookAuthor имеет составной PK. Здесь добавлен технический `id` для простого использования стандартного DRF; пара (book, author) остаётся уникальной, как и (book, author_order). Других сущностей предметной области не добавлено. Django и Djoser создают собственные служебные таблицы для пользователей, токенов и сессий.

## Связи

- Book — Author: M:N через BookAuthor.
- Reader — ReaderHallPeriod и Hall — ReaderHallPeriod: 1:M.
- Book — StockMovement: 1:M. Hall — StockMovement: две независимые 1:M связи (источник и получатель могут отсутствовать).
- Book, Reader, Hall — Loan: три связи 1:M.

![ER-диаграмма библиотеки](assets/library-er.svg)

??? info "Связи в нотации Mermaid"

    ```mermaid
    erDiagram
        BOOK ||--o{ BOOK_AUTHOR : has
        AUTHOR ||--o{ BOOK_AUTHOR : writes
        READER ||--o{ READER_HALL_PERIOD : registers
        HALL ||--o{ READER_HALL_PERIOD : accepts
        BOOK ||--o{ STOCK_MOVEMENT : moves
        HALL |o--o{ STOCK_MOVEMENT : source
        HALL |o--o{ STOCK_MOVEMENT : destination
        BOOK ||--o{ LOAN : issued
        READER ||--o{ LOAN : borrows
        HALL ||--o{ LOAN : issues
    ```

## Правила

Остаток в зале = сумма поступлений в зал минус сумма отправлений из зала. Свободный остаток = остаток фонда минус число незакрытых выдач из этого зала. Выдача не уменьшает фонд, потому что книга остается собственностью библиотеки. Потеря закрывает выдачу и создаёт списание. Списание свободных экземпляров и перевод не могут превышать свободный остаток.

Открытая регистрация — период с `end_at=NULL`. Для каждого читателя допускается не больше одного открытого периода. При переводе период закрывается, создаётся новый. Перерегистрация обновляет номер билета и дату подтверждения без разрыва периода. Исключение и выписка закрывают период, но сохраняют данные. При добровольной выписке сначала нужно закрыть выдачи. Массовое исключение применяется ко всем просрочившим перерегистрацию; их незакрытые выдачи сохраняются для последующего возврата или списания, но новые выдачи запрещены.

Вместимость — число людей, способных одновременно находиться в зале, не ограничение на количество зарегистрированных читателей. Посещаемость не учитывается, так как её нет в задании.

В Reader добавлено необязательное поле `user` (OneToOneField → Django User, уникальный FK). Старые записи сохраняются, связь можно заполнить позже. Сотрудники определяются по `is_staff` или `is_superuser`; обычный аккаунт видит только собственный билет и выдачи. Новых предметных таблиц нет.
