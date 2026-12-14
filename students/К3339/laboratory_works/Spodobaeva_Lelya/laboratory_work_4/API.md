# API библиотеки

Адрес локального сервера — `http://127.0.0.1:8003`. Тела запросов передаются как JSON. `{id}` обозначает целочисленный первичный ключ. Для защищённых запросов укажите заголовок `Authorization: Token <токен>`. Ресурсы библиотеки требуют `is_staff`. Без токена защищённый запрос возвращает HTTP 401, а обычный пользователь при запросе к библиотеке получает HTTP 403.

## Сервер ЛР3

В PostgreSQL хранятся книги, авторы, экземпляры, читатели и залы. Выдачи и история размещения позволяют восстановить состояние фонда и регистрации на дату отчёта. Модели находятся в `library/models.py`, представление данных — в `library/serializers.py`. Операции заполняют историю через `library/services.py`, а аналитические запросы и ежемесячный отчёт рассчитываются в `library/reports.py`. Маршруты DRF и Djoser перечислены ниже.

## Аккаунты

| Метод | Путь | Параметры и ответ |
|---|---|---|
| POST | `/auth/users/` | `username`, `email`, `password`. Создаёт обычный аккаунт, HTTP 201. |
| POST | `/auth/token/login/` | `username`, `password`. Возвращает `auth_token`, HTTP 200. |
| POST | `/auth/token/logout/` | Отзывает переданный токен, HTTP 204. |
| GET | `/auth/users/me/` | Возвращает `id`, `username` и `email`, HTTP 200. |
| PATCH, PUT | `/auth/users/me/` | Меняет `email`, HTTP 200. Для смены логина используется отдельная операция. |
| DELETE | `/auth/users/me/` | Удаляет текущий аккаунт по `current_password`, HTTP 204. |
| POST | `/auth/users/set_username/` | `new_username`, `current_password`. HTTP 204. |
| POST | `/auth/users/set_password/` | `new_password`, `current_password`. HTTP 204. |
| GET | `/auth/users/` | Список пользователей в пределах разрешений Djoser. |
| GET, PUT, PATCH, DELETE | `/auth/users/{id}/` | Работа с профилем в пределах разрешений Djoser. Поля совпадают с операциями `me`. |

Маршруты Djoser для восстановления и активации также зарегистрированы. Доставка писем зависит от настроенного почтового сервера.

| Метод | Путь | Поля |
|---|---|---|
| POST | `/auth/users/activation/` | `uid`, `token` |
| POST | `/auth/users/resend_activation/` | `email` |
| POST | `/auth/users/reset_password/` | `email` |
| POST | `/auth/users/reset_password_confirm/` | `uid`, `token`, `new_password` |
| POST | `/auth/users/reset_username/` | `email` |
| POST | `/auth/users/reset_username_confirm/` | `uid`, `token`, `new_username` |

## Ресурсы библиотеки

| Метод | Путь | Параметры |
|---|---|---|
| GET | `/api/` | Список ресурсов. |
| GET, POST | `/api/authors/` | Поле создания `full_name`. |
| GET, PUT, PATCH, DELETE | `/api/authors/{id}/` | Поле изменения `full_name`. |
| GET, POST | `/api/books/` | `title`, `publisher`, `publication_year`, `section`, `book_code`, `author_ids` (массив ID). |
| GET, PUT, PATCH, DELETE | `/api/books/{id}/` | Для изменения используются те же поля. GET возвращает авторов, экземпляры и сводку по залам. DELETE удаляет запись без экземпляров (204). Для книги с экземплярами возвращается 409. |
| GET, POST | `/api/rooms/` | `room_number`, `name`, `capacity`. |
| GET, PUT, PATCH | `/api/rooms/{id}/` | Те же поля. Ответ содержит читателей зала. |
| GET, POST | `/api/readers/` | `card_number`, `full_name`, `passport_number`, `birth_date` (ISO-дата), `address`, `phone`, `education` (`primary`, `secondary`, `higher`), `has_degree`, `room` (ID). |
| GET, PUT, PATCH, DELETE | `/api/readers/{id}/` | Редактирование сведений читателя. Зал и номер билета меняются отдельными операциями. `DELETE` исключает читателя, сохраняя историю. |
| POST | `/api/readers/{id}/transfer/` | `room` (ID нового зала). |
| POST | `/api/readers/{id}/register/` | `room` (ID зала). Восстанавливает регистрацию. |
| POST | `/api/readers/{id}/reregister/` | `card_number` (новый номер). |
| POST | `/api/readers/exclude-expired/` | Без параметров. Возвращает `count` и `reader_ids`. |
| GET, POST | `/api/copies/` | `book` (ID), `inventory_number`, `room` (ID). |
| GET, PUT, PATCH | `/api/copies/{id}/` | Меняется `inventory_number`. Книга экземпляра постоянна, для переезда есть операция `move`. |
| POST | `/api/copies/{id}/move/` | `room` (ID нового зала). |
| POST | `/api/copies/{id}/write-off/` | `reason`, необязательный флаг `lost` (по умолчанию false). |
| GET, POST | `/api/loans/` | Для выдачи передайте `reader` и `copy` (ID). |
| GET | `/api/loans/{id}/` | Карточка выдачи со сведениями о книге и экземпляре. |
| POST | `/api/loans/{id}/return/` | Без параметров. Закрывает выдачу. |

Для частичного изменения используйте `PATCH`. Списки сейчас возвращаются без пагинации и фильтров. Сторонних параметров сортировки в API нет.

## Аналитика и отчёт

| Метод | Путь | Параметры и результат |
|---|---|---|
| GET | `/api/analytics/readers/{reader_id}/books/` | ID читателя в пути. Вернутся открытые выдачи читателя. |
| GET | `/api/analytics/overdue-loans/` | Без параметров. Просроченные выдачи по читателям. |
| GET | `/api/analytics/rare-books/` | Без параметров. Выдачи книг с небольшим количеством экземпляров. |
| GET | `/api/analytics/readers-under-20/` | Без параметров. Число зарегистрированных читателей младше 20 лет. |
| GET | `/api/analytics/education/` | Без параметров. Статистика образования читателей. |
| GET | `/api/reports/monthly/` | Query-параметры `year` (1–9998) и `month` (1–12), например `?year=2026&month=11`. |
