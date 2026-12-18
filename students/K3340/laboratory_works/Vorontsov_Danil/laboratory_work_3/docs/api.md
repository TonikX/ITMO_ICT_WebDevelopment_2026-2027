# API альпинистского клуба

Основной адрес для локального запуска: `http://127.0.0.1:8000`. У запросов с JSON должен быть заголовок `Content-Type: application/json`.

## Учётные записи {#uchotnye-zapisi}

| Метод | Путь | Данные |
| --- | --- | --- |
| POST | `/api/auth/users/` | `username`, `password`, необязательный `email`. |
| POST | `/api/auth/token/login/` | `username` и `password`. Ответ содержит `auth_token`. |
| GET | `/api/auth/users/me/` | Данные текущего пользователя. |
| PATCH | `/api/auth/users/me/` | Изменение данных текущего пользователя, например `email`. |
| POST | `/api/auth/token/logout/` | Удаление активного токена. |

В защищённых запросах передавайте заголовок `Authorization: Token <auth_token>`. После регистрации пользователь может читать данные. Создавать и менять записи клуба может сотрудник с флагом `is_staff`. Для защиты можно использовать учётную запись, созданную командой `createsuperuser`.

~~~powershell
$base = 'http://127.0.0.1:8000'
$credential = Get-Credential -Message 'Учётная запись Django'
$body = @{
    username = $credential.UserName
    password = $credential.GetNetworkCredential().Password
} | ConvertTo-Json
$login = Invoke-RestMethod "$base/api/auth/token/login/" -Method Post -ContentType 'application/json' -Body $body
$headers = @{ Authorization = "Token $($login.auth_token)" }
Invoke-RestMethod "$base/api/auth/users/me/" -Headers $headers
~~~

## Сущности

Для каждой коллекции работают `GET` и `POST`. Для записи `{id}/` работают `GET`, `PUT`, `PATCH` и `DELETE`. Коллекции разбиты на страницы по 25 записей. В ответе списка поля `count`, `next`, `previous` и `results`.

| Путь коллекции | Поля записи |
| --- | --- |
| `/api/clubs/` | `name`, `country`, `city`, `contact_name`, `email`, `phone`. |
| `/api/climbers/` | `club` (ID), `full_name`, `address`. |
| `/api/mountains/` | `name`, `height_m`, `country`, `region`. |
| `/api/ascents/` | `mountain` и `organizer_club` (ID), `route_description`, `planned_start_at`, `planned_end_at`, необязательные `actual_start_at`, `actual_end_at`, `group_success` и `group_notes`. |
| `/api/participations/` | `ascent` и `climber` (ID), необязательные `summit_reached` и `incident`. |

Для клубов, альпинистов, вершин и восхождений есть поиск через `?search=...`. Если запись используется в других данных, удаление защищённой записи отвечает `409 Conflict`. Проверки полей возвращают `400 Bad Request`.

### Вложенные ответы

- `GET /api/mountains/{id}/` возвращает вершину и массив `ascents`. Это связь 1:N.
- `GET /api/ascents/{id}/` возвращает восхождение и массив `participants`. У каждой записи есть вложенный объект `climber`, результат и описание происшествия. Это связь M:N через `participation`.

### Как закрыть восхождение

1. Создать восхождение, передать ID вершины и организатора, маршрут и плановые даты.
2. Создать записи об участии через `POST /api/participations/`.
3. Указать фактический старт через `PATCH /api/ascents/{id}/`.
4. Указать `summit_reached` для каждого участника. Значение `false` означает, что он не дошёл до вершины. В `incident` можно описать происшествие.
5. Передать `actual_end_at` и `group_success` через `PATCH /api/ascents/{id}/`. В `group_notes` при необходимости добавить пояснение.

Передавайте даты и время в ISO 8601, например `2026-07-04T06:00:00+03:00`. Поля `planned_duration` и `actual_duration` возвращаются в ответах.

## Аналитика и отчёт

Для запросов с периодом нужны параметры `date_from` и `date_to` в формате `ГГГГ-ММ-ДД`. Обе даты включены, границы берутся по московскому времени. В выборку входит фактически начавшееся восхождение, которое пересекает период. Если дата завершения ещё отсутствует, для проверки пересечения используется текущее время.

| GET | Результат |
| --- | --- |
| `/api/analytics/climbers-by-period/` | Альпинисты, участвовавшие в восхождениях за период. Каждый человек возвращается один раз. |
| `/api/analytics/ascents-by-period/` | Группы, совершавшие восхождения за период. |
| `/api/analytics/climbers-per-mountain/` | Число разных людей, достигших каждой вершины. |
| `/api/analytics/unattempted-mountains/` | Вершины, для которых ещё не зарегистрировано фактическое начало восхождения. |
| `/api/analytics/ascents-per-climber/` | Сколько попыток совершил каждый альпинист на каждой горе. Учитываются начатые восхождения с любым исходом. |
| `/api/reports/ascents/` | По каждой вершине возвращает группы по времени старта, численность каждой группы и общий итог `total_participations`. Повторное участие того же человека в другой группе считается отдельно. |

Пример запроса после загрузки демонстрационных данных.

~~~powershell
Invoke-RestMethod "$base/api/reports/ascents/?date_from=2026-06-01&date_to=2026-07-31" -Headers $headers
~~~
