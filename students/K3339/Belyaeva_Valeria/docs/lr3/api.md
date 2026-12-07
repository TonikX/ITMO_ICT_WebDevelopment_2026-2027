# API завуча

Локальный адрес API — `http://127.0.0.1:8003`. Для доступа к школьным данным нужны заголовок `Authorization: Token <токен>` и разрешение `school.manage_school`.

## Учётная запись

| Метод и путь | Ввод | Ответ |
|---|---|---|
| POST `/auth/users/` | `username`, `password`, необязательный `email` | 201, данные учётной записи |
| POST `/auth/token/login/` | `username`, `password` | 200, `auth_token` |
| GET `/auth/users/me/` | Токен | 200, текущий пользователь |
| POST `/auth/token/logout/` | Токен | 204, токен удалён |

## Управление данными

Для списка используется `GET` (200), для создания — `POST` (201). Добавь `{id}/` к пути ресурса, чтобы прочитать запись (`GET`), изменить её (`PUT`, `PATCH`) или удалить (`DELETE`, 204). Ошибки: 400 для неверных данных, 403 при отсутствии прав и 404 для отсутствующей записи.

| Путь коллекции | Поля для записи |
|---|---|
| `/api/academic-years/` | `name`, `start_date`, `end_date` |
| `/api/quarters/` | `academic_year`, `number`, `start_date`, `end_date` |
| `/api/classrooms/` | `number`, `category` |
| `/api/teachers/` | `first_name`, `last_name`, `patronymic`, `qualification`, `position`, `user`, `assigned_classroom` |
| `/api/subjects/` | `name` |
| `/api/classes/` | `name`, `academic_year`, `homeroom_teacher` |
| `/api/students/` | `first_name`, `last_name`, `sex` (`male`, `female`), `school_class` |
| `/api/assignments/` | `teacher`, `school_class`, `subject`, `start_date`, `end_date` |
| `/api/lessons/` | `teaching_assignment`, `date`, `lesson_number`, `status`, `actual_teacher`, `classroom` |
| `/api/grades/` | `student`, `subject`, `quarter`, `value` |

Связи передаются как числовые ID. Даты используют формат `YYYY-MM-DD`. У учителя необязательны `patronymic`, `user` и `assigned_classroom`. Урок по умолчанию получает статус `planned`. `DELETE` у учителя и ученика переносит запись в архив. У остальных ресурсов при наличии защищённых связей возвращается 400.

## Вложенные ответы, аналитика и отчёт

| GET | Параметры | Ответ |
|---|---|---|
| `/api/classes/{id}/students/` | ID класса | Класс и вложенный список действующих учеников (1:N) |
| `/api/teachers/{id}/subjects/` | ID учителя | Учитель и вложенные предметы с классами и периодами (M:N) |
| `/api/analytics/subject-at-slot/` | `class_id`, `week_of`, `weekday` (1 = понедельник), `lesson_number` | Урок и предмет. `week_of` — любая дата нужной недели. 404, если активного урока нет |
| `/api/analytics/teacher-counts/` | `date` — по умолчанию сегодня | Все предметы с количеством назначенных на указанную дату учителей без повторов |
| `/api/analytics/similar-teachers/` | `class_id`, необязательная `date` | Другие учителя, у которых есть хотя бы один общий предмет с учителем информатики класса. 404 без назначения по информатике |
| `/api/analytics/class-composition/` | — | Число мальчиков и девочек по классам |
| `/api/analytics/classroom-counts/` | — | Количество кабинетов по категориям |
| `/api/reports/class/` | `class_id`, `quarter_id` | Отчёт в JSON |
| `/api/reports/class.csv` | `class_id`, `quarter_id` | Файл CSV с отчётом |

## Примеры запросов

Ниже используются ID из новой базы после выполнения `seed_demo`. В `TOKEN` подставляется токен, полученный на `POST /auth/token/login/`.

```bash
curl -H "Authorization: Token $TOKEN" \
  'http://127.0.0.1:8003/api/analytics/subject-at-slot/?class_id=1&week_of=2026-11-23&weekday=1&lesson_number=2'

curl -X PATCH -H "Authorization: Token $TOKEN" -H 'Content-Type: application/json' \
  -d '{"value":5}' 'http://127.0.0.1:8003/api/grades/1/'

curl -H "Authorization: Token $TOKEN" -o class-report.csv \
  'http://127.0.0.1:8003/api/reports/class.csv?class_id=1&quarter_id=1'
```

В отчёте JSON оценки в `students[].grades` идут в порядке `subjects`. Пропущенная оценка записывается как `null`.
