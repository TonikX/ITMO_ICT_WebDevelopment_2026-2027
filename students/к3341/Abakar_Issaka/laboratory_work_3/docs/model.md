# Модель данных

## ER-диаграмма

![ER-диаграмма](img/er.png)

Таблица `Floor` (этаж) вынесена отдельно по замечанию преподавателя: на неё ссылаются и номера (`Room.floor`), и график уборки (`CleaningSchedule.floor`).
Пользователи (регистрация и вход) используют стандартную модель `User` Django (`django.contrib.auth`) и Djoser.

## Описание таблиц

### RoomType — тип номера

| Поле | Тип | Описание |
|---|---|---|
| `id` | bigint | первичный ключ |
| `name` | varchar, уникальное | тип: `single` (одноместный), `double` (двухместный), `triple` (трёхместный) |
| `places` | smallint | количество мест, от 1 до 3 |
| `price_per_day` | decimal(10,2) | цена за сутки, больше 0 |

### Floor — этаж

| Поле | Тип | Описание |
|---|---|---|
| `id` | bigint | первичный ключ |
| `number` | smallint, уникальное | номер этажа |

### Room — номер гостиницы

| Поле | Тип | Описание |
|---|---|---|
| `id` | bigint | первичный ключ |
| `number` | varchar(10), уникальное | номер комнаты |
| `phone` | varchar(20) | телефон в номере |
| `floor` | FK → Floor | этаж (`PROTECT`, `related_name='rooms'`) |
| `room_type` | FK → RoomType | тип номера (`PROTECT`, `related_name='rooms'`) |

### Client — клиент

| Поле | Тип | Описание |
|---|---|---|
| `id` | bigint | первичный ключ |
| `passport_number` | varchar(20), уникальное | номер паспорта |
| `last_name`, `first_name` | varchar(50) | фамилия, имя |
| `patronymic` | varchar(50), может быть пустым | отчество |
| `city` | varchar(100) | город |

### Stay — проживание (заселение и выселение)

Эта таблица связывает клиентов и номера: связь **многие-ко-многим** с дополнительными данными (даты).

| Поле | Тип | Описание |
|---|---|---|
| `id` | bigint | первичный ключ |
| `client` | FK → Client | клиент (`CASCADE`, `related_name='stays'`) |
| `room` | FK → Room | номер (`PROTECT`, `related_name='stays'`) |
| `check_in` | date | дата заселения |
| `check_out` | date, может быть `NULL` | дата выселения (`NULL` — клиент ещё живёт в номере) |

Ограничение базы данных `stay_checkout_after_checkin`: дата выселения не раньше даты заселения.

### Employee — сотрудник

| Поле | Тип | Описание |
|---|---|---|
| `id` | bigint | первичный ключ |
| `last_name`, `first_name` | varchar(50) | фамилия, имя |
| `patronymic` | varchar(50), может быть пустым | отчество |
| `hired_at` | date | дата приёма на работу |
| `fired_at` | date, может быть `NULL` | дата увольнения |

### CleaningSchedule — график уборки

| Поле | Тип | Описание |
|---|---|---|
| `id` | bigint | первичный ключ |
| `employee` | FK → Employee | сотрудник (`CASCADE`, `related_name='schedule'`) |
| `floor` | FK → Floor | этаж (`PROTECT`, `related_name='cleaning'`) |
| `weekday` | integer 0–6 | день недели (0 — понедельник, 6 — воскресенье) |

Ограничение `one_floor_per_day`: пара (`employee`, `weekday`) уникальна, то есть в один день недели сотрудник убирает один этаж.
Дополнительное правило проверяется в коде (см. раздел «Важные фрагменты кода»): в разные дни сотрудник убирает разные этажи.

## Связи

| Связь | Тип |
|---|---|
| `RoomType` → `Room` | один-ко-многим |
| `Floor` → `Room` | один-ко-многим |
| `Floor` → `CleaningSchedule` | один-ко-многим |
| `Employee` → `CleaningSchedule` | один-ко-многим |
| `Client` ↔ `Room` (через `Stay`) | многие-ко-многим |
