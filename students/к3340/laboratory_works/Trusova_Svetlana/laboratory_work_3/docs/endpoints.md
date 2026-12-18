# Авторизация и CRUD

Базовый адрес — `http://127.0.0.1:8000`. Все запросы с телом используют JSON, пути заканчиваются косой чертой.
Идентификаторы в примерах условны. Фактические id возвращаются при создании и в списках.

## Djoser

| Метод | Путь | Параметры и результат |
|---|---|---|
| POST | /auth/users/ | username, password, необязательный email. Создание пользователя, 201 |
| POST | /auth/token/login/ | username, password. Возвращает auth_token, 200 |
| GET | /auth/users/me/ | Возвращает id, username, email по токену |
| POST | /auth/token/logout/ | Отзывает токен, 204 |

В PowerShell зарегистрируйте пользователя и получите токен.

```powershell
$url = "http://127.0.0.1:8000"
$creds = Get-Credential -UserName "dean_demo" -Message "Пароль учебного пользователя"
$body = @{username=$creds.UserName; password=$creds.GetNetworkCredential().Password} | ConvertTo-Json
Invoke-RestMethod "$url/auth/users/" -Method Post -ContentType application/json -Body $body
$login = Invoke-RestMethod "$url/auth/token/login/" -Method Post -ContentType application/json -Body $body
$h = @{Authorization="Token " + $login.auth_token}
Invoke-RestMethod "$url/auth/users/me/" -Headers $h
```

### Разграничение доступа

Зарегистрированный пользователь может узнать свой профиль. Для доступа к данным сотрудника
администратор локально выполняет одну из команд в окружении колледжа.

```powershell
& $py college/manage.py set_role dean_demo dean
& $py college/manage.py set_role dispatcher_demo dispatcher
```

Вторая команда предполагает отдельную регистрацию dispatcher_demo. Повторный вызов заменяет роль,
значение none снимает её. Самостоятельно назначить себе роль через API нельзя.

Замдекана (dean) читает все данные и изменяет все ресурсы, кроме расписания.
Диспетчер (dispatcher) изменяет расписание и читает справочники, включая группы без состава студентов.
Ему недоступны оценки, персональные данные студентов и аналитика. Суперпользователь имеет полный доступ.

## Ресурсы

Для каждой строки таблицы доступны GET и POST по пути коллекции, а также GET, PUT, PATCH и DELETE
по пути с id, например `/api/teachers/2/`. GET возвращает список или объект, POST создаёт запись,
PUT передаёт полный набор обязательных полей, PATCH меняет отдельные поля, DELETE удаляет запись.
Идентификатор id назначается автоматически.

| Коллекция | Пример тела POST | Назначение |
|---|---|---|
| /api/rooms/ | `{"number":"201А"}` | Уникальный номер кабинета |
| /api/subjects/ | `{"name":"Математика"}` | Дисциплина |
| /api/teachers/ | `{"last_name":"Серов","first_name":"Павел","home_room":null}` | Преподаватель без кабинета |
| /api/assignments/ | `{"teacher":1,"subject":2}` | Уникальная пара преподавателя и дисциплины |
| /api/groups/ | `{"code":"ИС-11","course":1}` | Группа и курс |
| /api/students/ | `{"last_name":"Орлов","first_name":"Антон","group":1}` | Студент |
| /api/semesters/ | `{"starts_on":"2026-09-01","ends_on":"2026-12-31"}` | Даты включительно, без пересечений |
| /api/lessons/ | `{"room":1,"teacher":1,"subject":2,"group":1,"semester":1,"weekday":1,"lesson_no":2}` | Урок по понедельникам |
| /api/grades/ | `{"student":1,"subject":2,"semester":1,"mark":5}` | Оценка от 2 до 5 |

Вложенное чтение 1:N реализовано через GET /api/groups/1/ и поле students у замдекана.
Чтение M:N выполняет GET /api/teachers/1/ с полем subjects.
Изменять связи следует через students и assignments соответственно.

### Ввод оценок по группе

POST `/api/grades/batch/` создаёт или меняет оценки одним запросом. Ответ — массив сохранённых оценок.
Студенты без записи в entries сохраняют прежние оценки. Повтор студента, неверная группа или оценка отменяют весь пакет.

```json
{
  "group": 1, "semester": 1, "subject": 1,
  "entries": [{"student": 1, "mark": 5}, {"student": 2, "mark": 4}]
}
```

Пример исправления одной оценки и завершения сеанса.

```powershell
Invoke-RestMethod "$url/api/grades/1/" -Method Patch -Headers $h -ContentType application/json -Body '{"mark":4}'
Invoke-RestMethod "$url/auth/token/logout/" -Method Post -Headers $h
```

### Удаление и ошибки

Перед увольнением преподавателя переназначьте его уроки. Удаление студента с оценками требует
DELETE `/api/students/{id}/?confirm=yes`. Эта операция удаляет оценки и меняет прошлые ведомости.
Перевод студента с оценками в другую группу заблокирован. Удалить последнее занятие по предмету с оценками нельзя.

Коды ответов — 200 при чтении и обновлении, 201 при создании, 204 при удалении,
400 при неверных данных, 401 при отсутствии действующего токена, 403 при недостатке прав,
404 при неизвестном id в пути, 409 при конфликте ссылок или ограничений БД.
