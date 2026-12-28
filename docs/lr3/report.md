# Лабораторная работа №3. Библиотека

**Выполнил:** Прудий Ярослав  
**Группа:** К3342

## Цель работы

Освоить разработку REST API средствами Django и Django REST Framework.

## Индивидуальный вариант

Вариант 2 — «Библиотека». Сотрудники библиотеки ведут учёт книг и читателей, оформляют выдачу, возврат и списание книг. За выбранный месяц можно получить отчёт по каждому залу и по библиотеке в целом.

## Структура проекта

В `library_project` находятся настройки Django и маршруты проекта. Основная часть приложения реализована в `library_app`.

| Файл | Назначение |
|---|---|
| `models.py` | Модели и связи в PostgreSQL |
| `serializers.py` | Проверка данных и формирование ответа |
| `views.py`, `urls.py` | Обработка запросов и маршруты API |
| `services.py` | Регистрация читателей, перемещение и выдача книг |
| `reports.py` | Аналитика и месячный отчёт |

## Модель данных

[![Схема базы данных библиотеки](schema.png)](schema.png)

Одному изданию `Book` может соответствовать несколько экземпляров `BookCopy`. У издания есть шифр, у каждого экземпляра — свой инвентарный номер. Связь между книгами и авторами реализована через таблицу `book_author`.

```python
authors = models.ManyToManyField(Author, through="BookAuthor", related_name="books")
```

В `ReaderPlacement` и `CopyPlacement` хранится история закреплений за залами. При переводе закрывается предыдущий период и открывается новый. По этим данным можно определить, в каком зале находился экземпляр или числился читатель на выбранную дату.

## Реализация серверной части

### Регистрация и авторизация

Для регистрации и входа сотрудников используется Djoser. После входа сотрудник получает токен и передаёт его в заголовке `Authorization: Token <токен>`. Читатели хранятся отдельно в модели `Reader`.

### Получение информации о книге

Запрос `GET /api/books/1/` возвращает сведения об издании, его авторах и экземплярах. Вложенные сериализаторы позволяют получить за один запрос данные по связям «многие ко многим» и «один ко многим».

```python
class BookDetailSerializer(BookSerializer):
    authors = AuthorSerializer(many=True, read_only=True)
    copies = CopySerializer(many=True, read_only=True)
    stock_by_hall = serializers.SerializerMethodField()
```

### Выдача и возврат книги

Перед выдачей проверяется, что читатель состоит в библиотеке, а экземпляр не списан и не выдан другому читателю. Проверка и создание записи выполняются в одной транзакции.

```python
@transaction.atomic
def issue(copy, reader):
    reader = active_reader(reader.pk)
    copy = active_copy(copy.pk)
    if copy.loans.filter(closed_at=None).exists():
        raise ValidationError("Экземпляр уже выдан.")
    return BookLoan.objects.create(reader=reader, copy=copy, issued_at=timezone.now())
```

Пример запроса на выдачу книги

```http
POST /api/loans/ HTTP/1.1
Authorization: Token <токен>
Content-Type: application/json

{"copy": 2, "reader": 2}
```

Сервер вернул `201 Created`. При повторной попытке выдать тот же экземпляр сервер вернул `400 Bad Request` и сообщение «Экземпляр уже выдан».

Для возврата используется `POST /api/loans/2/return/`, где 2 — номер выдачи. При возврате заполняются `returned_at` и `closed_at`. При потере выдача закрывается без даты возврата, а экземпляр списывается.

### Аналитика и месячный отчёт

Для поиска книг, которые остались в одном или двух экземплярах, подсчитывается количество несписанных экземпляров каждого издания. Затем выбираются открытые выдачи этих книг.

```python
books = Book.objects.annotate(
    stock=Count("copies", filter=Q(copies__written_off_at=None))
).filter(stock__range=(1, 2))
```

Запрос `GET /api/reports/monthly/?year=2026&month=12` возвращает количество экземпляров и читателей на конец каждого дня декабря. Выданная книга остаётся в фонде своего зала. Новые читатели учитываются по залу первоначальной записи.

Фрагмент ответа за 18 декабря

```json
{
  "date": "2026-12-18",
  "halls": [
    {"hall": 1, "copies": 1, "readers": 3},
    {"hall": 2, "copies": 1, "readers": 0}
  ],
  "total": {"copies": 2, "readers": 3}
}
```

## Маршруты приложения

В таблицах `{id}` обозначает идентификатор записи. Метод `PUT` обновляет объект целиком, `PATCH` — отдельные поля.

### Авторизация и доступ к API

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| POST | `/auth/users/` | `username`, `password`, при необходимости `email` | 201, ID и данные пользователя |
| POST | `/auth/token/login/` | `username`, `password` | 200, `auth_token` |
| GET | `/auth/users/me/` | Токен | 200, `id`, `username`, `email` |
| POST | `/auth/token/logout/` | Токен | 204, токен отозван |
| GET | `/api/` | Токен | 200, ссылки на коллекции роутера |

### Авторы, книги и залы

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET | `/api/authors/` | — | 200, авторы |
| POST | `/api/authors/` | `full_name` | 201, автор с ID |
| GET | `/api/authors/{id}/` | ID автора | 200, автор |
| PUT, PATCH | `/api/authors/{id}/` | `full_name` | 200, обновлённый автор |
| DELETE | `/api/authors/{id}/` | ID автора | 204 |
| GET | `/api/books/` | — | 200, издания с ID авторов |
| POST | `/api/books/` | `title`, `publisher`, `publication_year`, `section`, `cipher`, `authors` | 201, издание |
| GET | `/api/books/{id}/` | ID издания | 200, издание с `authors`, `copies`, `stock_by_hall` |
| PUT, PATCH | `/api/books/{id}/` | Поля издания, в том числе `cipher` для переклассификации | 200, обновлённое издание |
| DELETE | `/api/books/{id}/` | ID издания без экземпляров | 204 |
| GET | `/api/halls/` | — | 200, залы |
| POST | `/api/halls/` | `hall_number`, `name`, `capacity` > 0 | 201, зал |
| GET | `/api/halls/{id}/` | ID зала | 200, зал с текущими закреплениями `readers` |
| PUT, PATCH | `/api/halls/{id}/` | Поля зала | 200, обновлённый зал |
| DELETE | `/api/halls/{id}/` | ID зала без истории размещений | 204 |

### Экземпляры книг

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET | `/api/copies/` | — | 200, все экземпляры, включая списанные |
| POST | `/api/copies/` | `book`, `inventory_number`, `hall` | 201, принятый экземпляр |
| GET | `/api/copies/{id}/` | ID экземпляра | 200, экземпляр и текущий зал |
| GET | `/api/copies/{id}/placements/` | ID экземпляра | 200, периоды размещения по времени |
| POST | `/api/copies/{id}/transfer/` | `hall` — ID нового зала | 200, экземпляр после перевода |
| POST | `/api/copies/{id}/write-off/` | `reason` — причина списания | 200, экземпляр с датой и причиной списания |

### Читатели

При создании карточки обязательны `ticket_number`, `last_name`, `first_name`, `passport`, `birth_date` в формате `YYYY-MM-DD`, `address`, `phone`, `education` и `hall`. Отчество `middle_name` и степень `academic_degree` необязательны. Значения `education` — `primary`, `secondary` и `higher`.

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET | `/api/readers/` | — | 200, все карточки, включая выписанных |
| POST | `/api/readers/` | Поля карточки и ID зала | 201, зарегистрированный читатель |
| GET | `/api/readers/{id}/` | ID читателя | 200, карточка с текущим залом |
| PUT, PATCH | `/api/readers/{id}/` | Поля карточки, кроме зала и билета | 200, обновлённая карточка |
| GET | `/api/readers/{id}/placements/` | ID читателя | 200, история закреплений |
| POST | `/api/readers/{id}/transfer/` | `hall` — ID нового зала | 200, карточка после перевода |
| POST | `/api/readers/{id}/reregister/` | Новый `ticket_number` или `{}` | 200, обновлена дата перерегистрации |
| POST | `/api/readers/{id}/exclude/` | ID читателя | 200, заполнено `excluded_at` |
| GET | `/api/readers/expired/` | — | 200, кандидаты на выписку |
| POST | `/api/readers/exclude-expired/` | — | 200, `count` и `excluded_ids` |
| GET | `/api/readers/{id}/loans/` | `?history=1` — вся история | 200, открытые выдачи или история |

### Выдача и возврат

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET | `/api/loans/` | — | 200, открытые и завершённые выдачи |
| POST | `/api/loans/` | `copy`, `reader` — ID экземпляра и читателя | 201, запись выдачи |
| GET | `/api/loans/{id}/` | ID выдачи | 200, запись с датами |
| POST | `/api/loans/{id}/return/` | ID выдачи | 200, закрытие с причиной `returned` |
| POST | `/api/loans/{id}/lost/` | ID выдачи | 200, закрытие с причиной `lost` и списание экземпляра |

### Аналитика и отчёт

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET | `/api/analytics/overdue/` | — | 200, читатели с открытой выдачей старше календарного месяца |
| GET | `/api/analytics/rare-books/` | — | 200, читатели и выдачи редких изданий |
| GET | `/api/analytics/under-20/` | — | 200, `count` активных читателей младше 20 лет |
| GET | `/api/analytics/education/` | — | 200, `total` и `percent` по образованию и степени |
| GET | `/api/reports/monthly/` | `year` от 1 до 9998, `month` от 1 до 12 | 200, `halls`, `new_readers` и массив `days` |

### Дополнительные маршруты Djoser

Почтовая активация отключена. Для восстановления доступа по почте требуется настройка отправки писем.

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET | `/auth/` | Токен | 200, ссылка на пользователей |
| GET | `/auth/users/` | Токен | 200, доступные профили |
| GET | `/auth/users/{id}/` | ID пользователя | 200, профиль |
| PUT, PATCH | `/auth/users/{id}/` | Поля профиля, например `email` | 200, профиль |
| DELETE | `/auth/users/{id}/` | `current_password` | 204 |
| PUT, PATCH | `/auth/users/me/` | Поля своего профиля | 200, профиль |
| DELETE | `/auth/users/me/` | `current_password` | 204 |
| POST | `/auth/users/set_password/` | `current_password`, `new_password` | 204 |
| POST | `/auth/users/set_username/` | `current_password`, `new_username` | 204 |
| POST | `/auth/users/activation/` | `uid`, `token` | 204 при активации |
| POST | `/auth/users/resend_activation/` | `email` | 400 при отключённой активации |
| POST | `/auth/users/reset_password/` | `email` | 204 при настроенном сбросе |
| POST | `/auth/users/reset_password_confirm/` | `uid`, `token`, `new_password` | 204 |
| POST | `/auth/users/reset_username/` | `email` | 204 при настроенном сбросе |
| POST | `/auth/users/reset_username_confirm/` | `uid`, `token`, `new_username` | 204 |
