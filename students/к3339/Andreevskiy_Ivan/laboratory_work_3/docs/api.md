# API гостиницы

Базовый адрес при локальном запуске: `http://127.0.0.1:8003`. Данные передаются в JSON. URL завершаются `/`.

## Авторизация Djoser

| Метод | URL | Данные |
| --- | --- | --- |
| POST | /auth/users/ | username, password, re_password |
| POST | /auth/token/login/ | username, password; ответ `auth_token` |
| POST | /auth/token/logout/ | Токен в заголовке; отзыв токена |
| GET | /auth/users/me/ | Текущий пользователь |

Токен передаётся как `Authorization: Token <auth_token>`. Дополнительно работает SessionAuthentication для browsable API. В браузере войдите через `/api-auth/login/` или `/admin/`.

Регистрация открыта и не выдаёт права администратора. Для `/api/` требуется `is_staff=True`. Локального сотрудника создаёт `python scripts/demo_admin.py`, собственную учётную запись — `python manage.py createsuperuser`. Реквизиты учебного администратора в `.local/access.txt`.

## CRUD таблиц

Каждый ресурс поддерживает GET списка, POST создания, GET объекта, PUT полного обновления, PATCH частичного и DELETE удаления.

| Ресурс | URL списка | Поля записи |
| --- | --- | --- |
| Этажи | /api/floors/ | number |
| Типы номеров | /api/room-types/ | name, capacity, daily_price |
| Номера | /api/rooms/ | number, floor, room_type, phone |
| Клиенты | /api/guests/ | passport_number, last_name, first_name, patronymic |
| Заселения | /api/stays/ | room, check_in, check_out, daily_rate, occupants |
| Гости заселения | /api/stay-guests/ | stay, guest, origin_city |
| Служащие | /api/employees/ | last_name, first_name, patronymic, hired_on, dismissed_on |
| График уборки | /api/cleaning-schedules/ | employee, floor, weekday, valid_from, valid_to |

Объект доступен по `/{id}/` после URL ресурса. FK передаются как числовые id. `id` генерируется сервером. Необязательные nullable-поля перечислены в [описании модели](model.md). `daily_rate` можно опустить при создании заселения; `occupants` при создании обязателен. Цены передавайте десятичной строкой, например `"3500.00"`.

Списки возвращают `{count, next, previous, results}`, по 20 объектов, следующая страница `?page=2`. Чтение объекта и actions возвращают объект без обёртки пагинации. Все аналитические выборки возвращаются целиком.

Коды: 200 чтение/изменение; 201 создание; 204 удаление; 400 неверные данные/бизнес-ограничение; 401 нет действительного токена; 403 недостаточно прав или ошибка CSRF для сессии; 404 неизвестный id; 409 удаление записи с защищённой историей или конфликт ограничения БД.

## Вложенные объекты

`GET /api/rooms/{id}/` возвращает `stays` — 1:N, а также `floor_details` и `type_details`.

`GET /api/stays/{id}/` возвращает `guests` — M:N с полными полями клиента и `memberships` — записи stay_guest с городом прибытия. Поля `stays`, `guests`, `memberships`, `*_details` доступны для чтения; менять связи нужно через id или `occupants`.

В `hotels/serializers.py` поля для чтения и записи разделены. Фрагмент сериализатора заселения:

```python
class StaySerializer(serializers.ModelSerializer):
    guests = GuestSerializer(many=True, read_only=True)
    occupants = OccupantInputSerializer(many=True, write_only=True, required=False, allow_empty=False)
    memberships = StayGuestSerializer(many=True, read_only=True)
```

При чтении клиент получает список гостей и сведения о каждом заселённом через промежуточную таблицу. При создании он передаёт идентификаторы гостей и города в `occupants`. При частичном обновлении можно оставить состав гостей без изменений.

## Поселение и выселение

`POST /api/stays/`:

```json
{
  "room": 2,
  "check_in": "2026-02-01",
  "check_out": null,
  "occupants": [
    {"guest": 1, "origin_city": "Москва"},
    {"guest": 2, "origin_city": "Казань"}
  ]
}
```

Укажите свободный номер и id существующих клиентов. Для незавершённого заселения передайте `check_out: null` или опустите его. Даты примерные; номер не должен иметь пересечений, клиенты не должны проживать в других номерах на эти даты. При ошибке любой участник операции откатывается вместе с заселением.

`POST /api/stays/{id}/checkout/`:

```json
{"date":"2026-02-04"}
```

Повторное выселение даёт 400. В этой модели все гости одного заселения выселяются вместе. Для исправления дат/тарифа используйте PATCH заселения. Для исправления состава передайте полный новый `occupants` в PATCH. Прямой перенос stay_guest в другое заселение запрещён.

## Увольнение и смена расписания

Приём: `POST /api/employees/` с ФИО и hired_on.

`POST /api/employees/{id}/dismiss/`:

```json
{"date":"2026-03-01"}
```

Закрывает назначения и фиксирует dismissed_on. Повторное увольнение даёт 400. Даты увольнения и окончания назначения не включаются в период работы.

`POST /api/employees/{id}/schedule/`:

```json
{
  "effective_from":"2026-02-01",
  "slots":[{"weekday":1,"floor":1},{"weekday":3,"floor":2}]
}
```

Это полный новый недельный график с выбранной даты, а не добавление к старому. Пустой `slots` снимает все назначения с даты. День недели: 1 — понедельник, 7 — воскресенье. Прежняя история сохраняется.

## Аналитические запросы

| GET URL | Параметры | Ответ |
| --- | --- | --- |
| /api/analytics/room-history/ | room_id, start, end | Заселения номера с полными гостями за период |
| /api/analytics/city-guests/ | city | client_count и список уникальных клиентов из города |
| /api/analytics/cleaners/ | guest_id, date; необязательный weekday | Ответственные за уборку этажа номера клиента в эту дату |
| /api/analytics/vacancies/ | Необязательная date (по умолчанию сегодня) | free_rooms и список свободных номеров |
| /api/analytics/concurrent-guests/ | guest_id, start, end | Клиенты, жившие одновременно с заданным, и их города |

`start` включается, `end` не включается. Даты в формате YYYY-MM-DD. Для cleaners дата нужна, чтобы правильно выбрать историческое расписание; если указан weekday, он должен совпадать с датой. Если клиент в эту дату не проживал, возвращается пустой список назначений.

```text
/api/analytics/room-history/?room_id=1&start=2026-01-01&end=2026-02-01
/api/analytics/city-guests/?city=Москва
/api/analytics/cleaners/?guest_id=1&date=2026-01-01&weekday=4
/api/analytics/vacancies/?date=2026-01-04
/api/analytics/concurrent-guests/?guest_id=1&start=2026-01-01&end=2026-02-01
```

Список одновременно проживавших клиентов исключает самого заданного клиента. Если гость в разных визитах приезжал из разных городов, возвращаются пары клиент–город; `client_count` считает уникальных людей.

## Квартальный отчёт

Фрагмент из `hotels/analytics.py` ограничивает проживание началом квартала и границей расчёта. Множество идентификаторов исключает повторный подсчёт клиента в одном номере.

```python
for stay in stays:
    left = max(start, stay.check_in)
    right = min(cutoff, stay.check_out or cutoff)
    nights = max((right - left).days, 0)
    if nights:
        by_room[stay.room_id]["client_ids"].update(guest.pk for guest in stay.guests.all())
        by_room[stay.room_id]["revenue"] += stay.daily_rate * nights
```


`GET /api/reports/quarterly/?quarter=1`. Год всегда текущий по Europe/Moscow. `quarter` от 1 до 4, необязательный `as_of=YYYY-MM-DD` ограничивает расчёт до начала выбранной даты. Значение по умолчанию — сегодня.

```json
{
  "year":2026,
  "quarter":1,
  "start":"2026-01-01",
  "end_exclusive":"2026-04-01",
  "as_of":"2026-12-09",
  "rooms":[{"room_id":1,"room_number":"101","floor":1,"revenue":"6000.00","client_count":1}],
  "floors":[{"number":1,"room_count":3}],
  "total_revenue":"16500.00"
}
```

Пример сокращён. Полный ответ содержит все номера и этажи. [Проверка расчёта на учебных данных](verification.md).

`GET /api/reports/quarterly/?quarter=1&export=csv` скачивает CSV с данными по номерам, этажам и итоговым доходом. Формулы и допущения — в [описании модели](model.md).
