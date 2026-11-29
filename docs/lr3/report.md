# Лабораторная работа №3. Django REST Framework

Выполнил. Артемов Илья, группа K3341. Вариант 3. Завуч школы.

## Цель работы

Изучить разработку REST API средствами Django REST Framework. Научиться выполнять выборки и агрегацию через Django ORM, описывать сериализаторы, обрабатывать запросы и настраивать авторизацию.

## Задание и программное обеспечение

Задача. Выполнить практические работы [3.1](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice1/) и [3.2](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice2/). Согласовать модель данных с преподавателем и реализовать API по [варианту 3](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/assignment/). Использовать Django, Django REST Framework, PostgreSQL и Djoser. Оформить отчёт средствами MkDocs.

## Структура работы

Код находится в `students/k3341/Artemov_Ilya/laboratory_work_3/`. В практике 3.1 используются модели автовладельцев из второй лабораторной. Для практики 3.2 создан проект с API воинов. Лабораторная часть выполнена в проекте `school_api`.

```text
laboratory_work_3/
├── .gitignore
├── requirements.txt
├── model.md              # проект модели данных варианта 3
├── schema.dbml            # таблицы PostgreSQL, поля и ограничения
├── schema.png             # диаграмма со связями между столбцами
├── practice_3_1/
│   └── queries.py        # создание объектов, выборки и агрегация ORM
├── practice_3_2/
│   ├── manage.py
│   ├── warriors_project/ # настройки и маршруты
│   └── warriors_app/     # модели, миграции, сериализаторы, API, набор данных
└── school_api/
    ├── manage.py
    ├── .env.example
    ├── config/           # PostgreSQL, DRF, Djoser и URL проекта
    └── school/           # ORM, CRUD, аналитика, PDF, admin, тесты
```

## Практическая работа 3.1. Запросы Django ORM

Задача. Заполнить базу учебными данными и выполнить запросы на фильтрацию, подсчёт и сортировку.

В скрипте `queries.py` используются четыре модели из второй работы. Это `CarOwner`, `Car`, `DriverLicense` и `Ownership`. Обратные связи заданы в моделях через `related_name`. Скрипт запускается через `manage.py shell` проекта `laboratory_work_2/practice_django` с отдельной базой PostgreSQL.

### Создание объектов

В базу добавлены 7 автовладельцев, 7 удостоверений, 6 автомобилей и 14 записей о владении. У каждого владельца одно удостоверение и от одного до трёх разных автомобилей. Владельцы и автомобили связаны отношением "многие ко многим" через `Ownership`, где хранятся даты владения. Перед сохранением `full_clean()` проверяет, в частности, что периоды одного автомобиля не пересекаются.

При повторном запуске скрипт находит уже созданные записи по тем же ключам. После каждого запуска он выводит автомобили, владельцев, удостоверения и периоды владения.

### Фильтрация

| Запрос | Django ORM | Результат |
| --- | --- | --- |
| Автомобили Toyota | `cars.filter(brand="Toyota")` | Camry и Corolla |
| Владельцы с именем Олег | `owners.filter(first_name="Олег")` | Олег Орлов и Олег Смирнов |
| Удостоверение случайного владельца | `owners.order_by("?").values_list("id", flat=True).first()`, затем `DriverLicense.objects.get(owner_id=owner_id)` | Например, для владельца с `id=6` получен объект `DriverLicense` № 3100000006 |
| Владельцы красных машин | `owners.filter(cars__color="красный").distinct()` | Волкова, Кузнецов, Лебедев, Орлов, Смирнов |
| Владение с 2010 года | `owners.filter(ownerships__start_date__year=2010).distinct()` | Смирнов и Соколова |

Связь `cars` даёт доступ к автомобилям владельца. По связи `ownerships` выполняется фильтрация по датам владения. Через `driver_licenses` запрашиваются сведения об удостоверениях.

### Агрегация и сортировка

| Запрос | Метод | Результат |
| --- | --- | --- |
| Дата выдачи самого старого удостоверения | `aggregate(oldest=Min("issue_date"))` | 01.05.2008 |
| Последняя дата начала владения автомобилем модели Camry | `filter(car__model_name="Camry").aggregate(latest=Max("start_date"))` | 01.01.2023 |
| Число автомобилей каждого владельца | `annotate(car_count=Count("cars", distinct=True))` | Смирнов - 3, Волкова - 2, Орлов - 1, Белова - 2, Кузнецов - 2, Соколова - 1, Лебедев - 3 |
| Число автомобилей каждой марки | `values("brand").annotate(car_count=Count("id")).order_by("brand")` | Hyundai - 1, Kia - 2, Lada - 1, Toyota - 2 |
| Владельцы по дате выдачи удостоверения | `annotate(first_issue=Min("driver_licenses__issue_date")).order_by("first_issue", "pk").distinct()` | Смирнов, Соколова, Волкова, Орлов, Кузнецов, Белова, Лебедев |

## Практическая работа 3.2. API на Django REST Framework

Задача. Реализовать просмотр и добавление умений, вывести списки воинов с профессиями и умениями. Добавить просмотр, изменение и удаление воина по идентификатору.

### Модель данных

Проект использует SQLite, как в примере практики. В `Profession` хранятся название и описание профессии, в `Skill` - название умения. У `Warrior` есть имя, раса, уровень и необязательная профессия. Воины и умения связаны отношением "многие ко многим" через `SkillOfWarrior`. Эта модель хранит уровень владения умением. Пара "воин, умение" уникальна.

### Адреса API

| Метод | Эндпоинт | Ответ |
| --- | --- | --- |
| `GET` | `/war/skills/` | Список умений (`200`) |
| `POST` | `/war/skills/` | Создание умения по полю `title` (`201`) |
| `GET` | `/war/warriors/professions/` | Список воинов с полными сведениями о профессиях (`200`) |
| `GET` | `/war/warriors/skills/` | Список воинов с умениями и уровнем владения каждым (`200`) |
| `GET` | `/war/warriors/<id>/` | Воин с профессией и умениями (`200`) |
| `PUT`, `PATCH` | `/war/warriors/<id>/` | Обновлённая запись воина (`200`) |
| `DELETE` | `/war/warriors/<id>/` | Удаление воина (`204`) |

Для просмотра и добавления умений используется `APIView`. Списки воинов обрабатывает `ListAPIView`, запросы к записи отдельного воина - `RetrieveUpdateDestroyAPIView`. Профессии загружаются вместе с воинами через `select_related()`. Через `prefetch_related()` одним дополнительным запросом загружаются записи `SkillOfWarrior` и связанные умения. Сериализатор выводит эти данные вместе с воином в одном HTTP-ответе.

### Пример работы

Запрос `PATCH` частично обновляет запись воина. Поле `profession_id` задаёт профессию, а `skill_levels` заменяет список умений целиком. Оба поля можно опустить. Чтобы удалить связь с профессией, передаётся `profession_id: null`. Чтобы очистить список умений, передаётся `skill_levels: []`.

```json
{
  "level": 48,
  "profession_id": 2,
  "skill_levels": [{"skill": 1, "level": 35}]
}
```

Если переданы неверные данные, сервер возвращает HTTP 400. Если воин не найден, возвращается HTTP 404. При удалении воина удаляются его связи `SkillOfWarrior`. Записи умений остаются в справочнике.

## Лабораторная часть. Вариант 3 - завуч школы

Задача. Реализовать API для учёта учителей, учеников, классов, предметов, четвертей, расписания и успеваемости. Добавить пять запросов по варианту и формирование ведомости успеваемости.

Перед реализацией схема доработана по замечаниям преподавателя. Описание предметной области и схема приведены в [документе для согласования](https://docs.google.com/document/d/1-ZhWG2yUgJhescTzgv9bwudj4bLvTN-dHJG6E0gdJVY).

### Модель данных

Кабинет проведения хранится у урока в `lesson.classroom_id`. У учителя кабинет необязателен и хранится в `teacher.assigned_classroom_id`. У учителя также указываются квалификация и должность. Закреплённый учитель задаётся в `teaching_assignment.teacher_id`. Когда урок проводит другой учитель, его идентификатор записывается в `lesson.actual_teacher_id`. Если замены нет, урок проводит закреплённый учитель.

В приложении описаны десять моделей.

| Модель | Таблица PostgreSQL | Поля |
| --- | --- | --- |
| `Classroom` | `classroom` | `id`, `number`, `kind` |
| `Teacher` | `teacher` | `id`, `last_name`, `first_name`, `patronymic`, `qualification`, `role`, `assigned_classroom_id` |
| `Subject` | `subject` | `id`, `name` |
| `SchoolClass` | `school_class` | `id`, `label`, `academic_year`, `class_teacher_id` |
| `Quarter` | `quarter` | `id`, `academic_year`, `number`, `starts_on`, `ends_on` |
| `Student` | `student` | `id`, `last_name`, `first_name`, `sex` |
| `TeachingAssignment` | `teaching_assignment` | `id`, `school_class_id`, `subject_id`, `quarter_id`, `teacher_id` |
| `Enrollment` | `enrollment` | `id`, `student_id`, `school_class_id`, `quarter_id` |
| `Lesson` | `lesson` | `id`, `teaching_assignment_id`, `classroom_id`, `actual_teacher_id`, `weekday`, `lesson_number` |
| `QuarterGrade` | `quarter_grade` | `id`, `enrollment_id`, `teaching_assignment_id`, `value` |

![Схема базы данных завуча школы](images/schema.png)

Для идентификаторов используется `AutoField`, для целочисленных значений - `IntegerField`. Ученик зачисляется в класс на четверть через `Enrollment`. Для пары "ученик, четверть" допускается одно зачисление. Оценка связана с зачислением и назначением по предмету. Класс и четверть у зачисления и назначения должны совпадать. Допустимые оценки от 2 до 5. Четверти не пересекаются. Дни начала и окончания входят в период.

Учителя и предметы связаны отношением "многие ко многим" через `TeachingAssignment`.

```python
subjects = models.ManyToManyField(
    "Subject",
    through="TeachingAssignment",
    through_fields=("teacher", "subject"),
    related_name="teachers",
)
```

Промежуточная модель `TeachingAssignment` также хранит класс и четверть. Для обратных связей используются имена `teaching_assignments`, `enrollments`, `grades`, `lessons`, `supervised_classes` и `replacement_lessons`. Запрос `teacher.teaching_assignments.filter(quarter=quarter)` возвращает назначения учителя на четверть. Запрос `school_class.enrollments.filter(quarter=quarter)` возвращает состав класса.

Параметры подключения к PostgreSQL заданы в `config/settings.py`.

```python
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": os.environ.get("DB_NAME", "web_lab3_school"),
    "USER": os.environ.get("DB_USER", "web_lab3"),
    "PASSWORD": os.environ.get("DB_PASSWORD", ""),
    "HOST": os.environ.get("DB_HOST", "127.0.0.1"),
    "PORT": os.environ.get("DB_PORT", "55433"),
}}
```

Секретный ключ и параметры локальной базы читаются из `school_api/.env`. В `.gitignore` указаны `.env`, виртуальное окружение, локальный кластер PostgreSQL, база SQLite практики и кеш Python.

### CRUD и сериализация

Для десяти ресурсов через `ModelViewSet` реализованы создание, просмотр, изменение и удаление записей. Адреса приведены относительно `/api/`.

| Метод | Адрес относительно `/api/` | Действие |
| --- | --- | --- |
| `GET` | `<ресурс>/` | Список объектов |
| `POST` | `<ресурс>/` | Создание объекта |
| `GET` | `<ресурс>/<id>/` | Объект по id |
| `PUT` | `<ресурс>/<id>/` | Обновление с передачей обязательных полей |
| `PATCH` | `<ресурс>/<id>/` | Частичное изменение |
| `DELETE` | `<ресурс>/<id>/` | Удаление |

Вместо `<ресурс>` подставляется адрес из таблицы.

| Адрес | Содержимое |
| --- | --- |
| `classrooms` | Кабинеты |
| `teachers` | Учителя |
| `subjects` | Предметы |
| `classes` | Учебные классы |
| `quarters` | Четверти |
| `students` | Ученики |
| `teaching-assignments` | Назначения учителей |
| `enrollments` | Зачисления |
| `lessons` | Уроки |
| `grades` | Четвертные оценки |

Сериализаторы преобразуют записи в JSON и проверяют данные запроса. Для изменения оценки отправляется `PATCH /api/grades/1/` с телом `{"value": 5}`. Для замены учителя отправляется `PATCH /api/lessons/2/` с телом `{"actual_teacher": 4}`.

В JSON имена полей связей указаны без суффикса `_id`. Это `school_class`, `quarter`, `teacher`, `student`, `subject`, `classroom`, `enrollment`, `teaching_assignment` и `actual_teacher`. В этих полях передаются числовые идентификаторы существующих записей. Для очистки необязательной связи передаётся `null`. Урок можно создать с телом `{"teaching_assignment": 1, "classroom": 1, "weekday": 1, "lesson_number": 1, "actual_teacher": null}`.

```python
class QuarterGradeSerializer(ValidatedModelSerializer):
    class Meta:
        model = QuarterGrade
        fields = ("id", "enrollment", "teaching_assignment", "value")

class QuarterGradeViewSet(SchoolViewSet):
    queryset = QuarterGrade.objects.select_related(
        "enrollment__school_class", "enrollment__quarter",
        "teaching_assignment__school_class", "teaching_assignment__quarter",
    )
    serializer_class = QuarterGradeSerializer
```

Перед сохранением `ValidatedModelSerializer` создаёт копию объекта для проверки и вызывает `full_clean()`. В `SchoolViewSet` изменения выполняются в транзакции. При ошибке модели формируется ответ DRF.

Сервер возвращает HTTP 201 при создании, HTTP 200 при чтении и изменении, HTTP 204 при удалении. Если данные неверны, в расписании есть конфликт или запись защищена связью, возвращается HTTP 400. Если запись не найдена, возвращается HTTP 404. Для запроса без действующей авторизации возвращается HTTP 401.

При удалении ученика удаляются его зачисления и оценки. При удалении учителя очищаются ссылки на него в классах, назначениях и заменах. Чтобы удалить запись справочника, на которую ссылаются занятия или оценки, сначала нужно изменить связанные записи. Если после удаления заменяющего учителя у закреплённого учителя окажутся два урока в одно время, сервер отклоняет удаление до исправления расписания.

### Вложенные GET-ответы

| Адрес | Связь | Содержимое ответа |
| --- | --- | --- |
| `/api/classes/<id>/students/?quarter=<id>` | 1:M | Класс, четверть и зачисления со вложенными сведениями об учениках |
| `/api/teachers/<id>/subjects/?quarter=<id>` | M:N | Учитель, четверть, уникальные предметы и назначения со вложенными предметами и классами |

Если в ответе есть список связанных объектов, для вложенного сериализатора задаётся `many=True`. Связанные записи загружаются через `select_related()`. Если учитель ведёт предмет в нескольких классах, `distinct()` выводит этот предмет один раз.

### Аналитические запросы варианта

Если параметр `quarter` пропущен, сервер выбирает четверть по текущей дате в Москве. Если дата не входит ни в одну четверть, сервер предлагает указать её идентификатор. Параметр `school_class` задаёт идентификатор класса, `weekday` принимает значения от 1 до 7, а `lesson_number` - положительное целое число.

| Адрес | Параметры | Результат |
| --- | --- | --- |
| `/api/analytics/lesson/` | `school_class`, `weekday`, `lesson_number`, необязательный `quarter` | Урок со вложенными предметом, классом, кабинетом, закреплённым и фактическим учителями |
| `/api/analytics/subject-teachers/` | Необязательный `quarter` | Число разных закреплённых учителей по каждому предмету |
| `/api/analytics/similar-teachers/` | `school_class`, необязательный `quarter` | Другие учителя с тем же набором предметов, что у учителя информатики заданного класса |
| `/api/analytics/class-students/` | Необязательный `quarter` | Число мальчиков и девочек в каждом классе, в том числе нулевые значения |
| `/api/analytics/classrooms/` | Нет | Количество кабинетов типов `basic`, `profile` и общее число |

В третьем запросе сервер находит учителя класса по названию предмета "Информатика". Затем сравнивает наборы предметов за четверть. Через `annotate()` считаются все предметы и предметы, совпавшие с исходным набором. В ответ попадают другие учителя с полностью совпадающим набором.

В запросе по предметам `Count(..., distinct=True)` считает каждого учителя один раз. Число мальчиков и девочек рассчитывается через `Count` с условиями, а число кабинетов - через `aggregate()`.

```python
subjects = Subject.objects.annotate(teacher_count=Count(
    "teaching_assignments__teacher_id",
    filter=Q(teaching_assignments__quarter=quarter),
    distinct=True,
))
```

На учебных данных информатику в 7А ведёт Анна Иванова. Такой же набор предметов ведёт Павел Сидоров. Информатику и математику ведут по два учителя, русский язык - один. В 7А два мальчика и одна девочка. В 7Б один мальчик и две девочки. В 8А учеников нет. В базе два кабинета для базовых дисциплин и два для профильных.

### Ведомость успеваемости

Запрос `GET /api/classes/<id>/performance/?quarter=<id>` возвращает ведомость в JSON. Запрос `GET /api/classes/<id>/performance/pdf/?quarter=<id>` возвращает PDF для скачивания. Если параметр `quarter` пропущен, четверть определяется по тому же правилу, что и в аналитических запросах. В ведомости указаны класс, четверть, классный руководитель, число учеников, предметы, оценки и средние баллы.

Средний балл по предмету считается по выставленным оценкам в его столбце, средний балл по классу - по всем выставленным оценкам ведомости. Если оценок нет, средний балл также отсутствует. Результаты округляются до сотых. В JSON пропуски обозначены как `null`, в PDF - дефисом.

Для 7А выставлено девять оценок. Средний балл по математике - 4,00, по информатике - 4,67, по русскому языку - 3,67. Средний по классу равен `(5 + 5 + 4 + 4 + 5 + 4 + 3 + 4 + 3) / 9 = 4,11`.

PDF формируется средствами ReportLab. В проект включены шрифт DejaVu с поддержкой кириллицы и его лицензия. Длинные названия переносятся внутри ячеек. На каждой новой странице повторяется заголовок таблицы. Если предметов больше шести, ведомость делится на части по шесть предметов.

### Проверки целостности

Проверки моделей находятся в `models.py`. Учебный год класса должен совпадать с учебным годом четверти. Оценку можно выставить только за предмет из назначения, которое соответствует классу и четверти зачисления ученика. Четверти не должны пересекаться, а уроки не должны создавать конфликтов в расписании.

При смене закреплённого учителя заново проверяются его уроки. При изменении зачисления или назначения заново проверяются связанные оценки. Если проверка не проходит, сервер отклоняет изменение.

Изменения выполняются в транзакции. Блокировка `pg_advisory_xact_lock()` позволяет изменять данные школы только одному запросу за раз. Поэтому два одновременных запроса не могут занять одно и то же место в расписании. Ограничения уникальности и `CHECK` из схемы создаются в PostgreSQL миграцией `0001_initial.py`.

### Djoser

| Метод и адрес | Назначение |
| --- | --- |
| `POST /auth/users/` | Регистрация по `username`, `password`, `re_password` |
| `POST /auth/token/login/` | Вход по `username` и `password`, получение `auth_token` |
| `GET /auth/users/me/` | Информация о текущем пользователе |
| `PATCH /auth/users/me/` | Изменение доступных полей текущего пользователя |
| `POST /auth/token/logout/` | Выход и удаление токена |
| `POST /auth/users/set_password/` | Изменение пароля по `current_password` и `new_password`, с отзывом токена |

Регистрация, вход и работа с данными пользователя реализованы через Djoser. Django хранит пароли в виде хешей. Данные школы доступны после входа. При обращении к API по токену передаётся заголовок `Authorization: Token <auth_token>`. В браузере можно войти через форму DRF по адресу `/api-auth/login/`. Поле `Teacher.role` хранит должность сотрудника.

Адреса Djoser подключены в `urls.py` через `include()`.

```python
path("auth/", include("djoser.urls")),
path("auth/", include("djoser.urls.authtoken")),
```

## Запуск на macOS

### Запуск подготовленных проектов

Для локального запуска подготовлены виртуальное окружение `.venv` и база `web_lab3_school`. Кластер PostgreSQL находится в `.postgres` и использует порт **55433**. Параметры подключения и случайный секретный ключ заданы в `school_api/.env`.

1. В терминале VS Code (**Terminal → New Terminal**) выполняется переход в папку работы и активация окружения. В `PATH` добавляется путь к командам PostgreSQL.

   ```bash
   cd /Users/goodkid/ITMO_ICT_WebDevelopment_2026-2027/students/k3341/Artemov_Ilya/laboratory_work_3
   source .venv/bin/activate
   export PATH="/Library/PostgreSQL/18/bin:$PATH"
   ```

2. Состояние PostgreSQL проверяется командой.

   ```bash
   pg_ctl -D "$PWD/.postgres" status
   ```

   Если сервер остановлен, он запускается командой.

   ```bash
   pg_ctl -D "$PWD/.postgres" -l "$PWD/.postgres/server.log" -o "-h 127.0.0.1 -k /tmp -p 55433" -w start
   ```

3. В папке `school_api` применяются миграции и запускается сервер.

   ```bash
   cd school_api
   python manage.py migrate
   python manage.py runserver 127.0.0.1:8004
   ```

   Учебные данные уже загружены. Команда `python manage.py seed_demo` восстанавливает учебные записи и выводит идентификаторы 7А и второй четверти. В подготовленной базе оба идентификатора равны 1.

4. Учётная запись создаётся через [форму Djoser](http://127.0.0.1:8004/auth/users/). В форме `POST` заполняются `username`, `password` и `re_password`. Логин и пароль выбирает пользователь. Ответ `201 Created` подтверждает регистрацию. До входа запрос списка пользователей возвращает HTTP 401. Форма регистрации доступна внизу страницы.

5. Для входа используются созданные логин и пароль. [Форма входа DRF](http://127.0.0.1:8004/api-auth/login/).

   После входа можно открыть [главную страницу API](http://127.0.0.1:8004/api/), [список учителей](http://127.0.0.1:8004/api/teachers/), [состав 7А](http://127.0.0.1:8004/api/classes/1/students/?quarter=1), [число учителей по предметам](http://127.0.0.1:8004/api/analytics/subject-teachers/?quarter=1), [ведомость 7А в JSON](http://127.0.0.1:8004/api/classes/1/performance/?quarter=1) и [ведомость 7А в PDF](http://127.0.0.1:8004/api/classes/1/performance/pdf/?quarter=1).

6. Для проверки входа по токену логин и пароль отправляются через [форму Djoser для получения токена](http://127.0.0.1:8004/auth/token/login/). Значение `auth_token` из ответа подставляется в команды в другом терминале.

   ```bash
   SCHOOL_TOKEN='вставить_полученный_токен'
   curl -H "Authorization: Token $SCHOOL_TOKEN" http://127.0.0.1:8004/auth/users/me/
   curl -H "Authorization: Token $SCHOOL_TOKEN" 'http://127.0.0.1:8004/api/analytics/lesson/?school_class=1&quarter=1&weekday=1&lesson_number=2'
   curl -H "Authorization: Token $SCHOOL_TOKEN" 'http://127.0.0.1:8004/api/classes/1/performance/pdf/?quarter=1' --output ~/Downloads/class-7A.pdf
   ```

7. Для входа в Django Admin в отдельном терминале создаётся суперпользователь.

   ```bash
   cd /Users/goodkid/ITMO_ICT_WebDevelopment_2026-2027/students/k3341/Artemov_Ilya/laboratory_work_3
   source .venv/bin/activate
   cd school_api
   python manage.py createsuperuser
   ```

   Имя, email и пароль вводятся в терминале. При вводе пароля символы не отображаются. После создания пользователя можно войти в [панель администратора](http://127.0.0.1:8004/admin/).

8. Основное приложение проверяется из папки `school_api`.

   ```bash
   cd /Users/goodkid/ITMO_ICT_WebDevelopment_2026-2027/students/k3341/Artemov_Ilya/laboratory_work_3/school_api
   ../.venv/bin/python manage.py check
   ../.venv/bin/python manage.py makemigrations --check --dry-run
   ../.venv/bin/python manage.py test school --noinput
   ```

   Тесты используют отдельную базу `test_web_lab3_school`. Роль PostgreSQL должна иметь право создавать тестовые базы. Роль подготовленного локального кластера это право имеет.

9. Сервер Django останавливается сочетанием **Control+C**. После завершения работы с проектами PostgreSQL останавливается из папки `laboratory_work_3`.

   ```bash
   cd /Users/goodkid/ITMO_ICT_WebDevelopment_2026-2027/students/k3341/Artemov_Ilya/laboratory_work_3
   /Library/PostgreSQL/18/bin/pg_ctl -D "$PWD/.postgres" -m fast -w stop
   ```

### Практические работы

Практика 3.1 использует отдельную базу `web_lab3_practice31` в том же кластере PostgreSQL. Перед запуском скрипта кластер должен работать. Если базы ещё нет, она создаётся командой `/Library/PostgreSQL/18/bin/createdb -h /tmp -p 55433 -U web_lab3 web_lab3_practice31`.

```bash
cd /Users/goodkid/ITMO_ICT_WebDevelopment_2026-2027/students/k3341/Artemov_Ilya/laboratory_work_3
source .venv/bin/activate
export DB_NAME=web_lab3_practice31 DB_USER=web_lab3 DB_PASSWORD="" DB_HOST=/tmp DB_PORT=55433
python ../laboratory_work_2/practice_django/manage.py migrate
python ../laboratory_work_2/practice_django/manage.py shell < practice_3_1/queries.py
unset DB_NAME DB_USER DB_PASSWORD DB_HOST DB_PORT
```

Практика 3.2 запускается в отдельном терминале. После миграций загружается набор `demo` и запускается сервер.

```bash
cd /Users/goodkid/ITMO_ICT_WebDevelopment_2026-2027/students/k3341/Artemov_Ilya/laboratory_work_3
source .venv/bin/activate
cd practice_3_2
python manage.py migrate
python manage.py loaddata demo
python manage.py runserver 127.0.0.1:8003
```

После запуска доступны [список умений](http://127.0.0.1:8003/war/skills/), [список воинов с профессиями](http://127.0.0.1:8003/war/warriors/professions/) и [карточка воина](http://127.0.0.1:8003/war/warriors/1/). Повторная загрузка `demo` восстанавливает исходные учебные записи с их идентификаторами.

### MkDocs

Сайт документации запускается из корня репозитория.

```bash
cd /Users/goodkid/ITMO_ICT_WebDevelopment_2026-2027
.venv/bin/mkdocs serve -a 127.0.0.1:8002
```

Сборка проверяется командой `.venv/bin/mkdocs build --strict --site-dir /tmp/web-lab3-site`. [Отчёт в MkDocs](http://127.0.0.1:8002/lr3/report/).

### Повторное развёртывание из исходного кода

1. Установить Python 3.13 и PostgreSQL. На текущем Mac PostgreSQL 18 находится в `/Library/PostgreSQL/18/bin`.
2. В папке `laboratory_work_3` создать окружение и установить зависимости.

   ```bash
   python3.13 -m venv .venv
   source .venv/bin/activate
   python -m pip install --only-binary=:all: -r requirements.txt
   ```

3. Создать локальный кластер, если его ещё нет, и запустить сервер.

   ```bash
   export PATH="/Library/PostgreSQL/18/bin:$PATH"
   initdb -D .postgres -U web_lab3 --auth-local=trust --auth-host=scram-sha-256 --encoding=UTF8 --locale=C
   pg_ctl -D "$PWD/.postgres" -l "$PWD/.postgres/server.log" -o "-h 127.0.0.1 -k /tmp -p 55433" -w start
   psql -h /tmp -p 55433 -U web_lab3 -d postgres
   ```

   В открывшемся SQL Shell задать пароль роли и создать базы.

   ```text
   \password web_lab3
   CREATE DATABASE web_lab3_school OWNER web_lab3;
   CREATE DATABASE web_lab3_practice31 OWNER web_lab3;
   \q
   ```

4. Скопировать `school_api/.env.example` в `school_api/.env`, указать пароль роли в `DB_PASSWORD`. Сгенерировать секретный ключ командой `python -c 'import secrets; print(secrets.token_urlsafe(48))'` и вставить результат в `DJANGO_SECRET_KEY`.
5. Из `school_api` выполнить `python manage.py migrate`, `python manage.py seed_demo`, затем `python manage.py runserver 127.0.0.1:8004`. Зарегистрировать пользователя по шагам выше.

## Соответствие требованиям максимального балла

| Требование | Реализация |
| --- | --- |
| Практика 3.1 с запросами ORM, `related_name` и M:N | `practice_3_1/queries.py`, создание данных и все задания на выборки и агрегацию |
| Практика 3.2 | `practice_3_2`, требуемые эндпоинты для умений и воинов |
| Схема данных и замечания преподавателя | `schema.dbml`, `schema.png`, модель Django ORM и миграции |
| Django, DRF и PostgreSQL | `school_api/config`, `school_api/school` |
| Регистрация, токены и текущий пользователь через Djoser | `/auth/users/`, `/auth/token/login/`, `/auth/token/logout/`, `/auth/users/me/` |
| CRUD по логике приложения | Все десять ресурсов `/api/` |
| Вложенные GET 1:M и M:N | `/api/classes/<id>/students/`, `/api/teachers/<id>/subjects/` |
| Пять запросов варианта | `/api/analytics/` |
| Документ об успеваемости | `/api/classes/<id>/performance/pdf/` |
| Документация MkDocs и `.gitignore` | Этот отчёт, корневая навигация и `laboratory_work_3/.gitignore` |

## Проверка результата

На PostgreSQL выполнены 13 автоматических тестов основного приложения. Все тесты завершились с результатом `OK`. Проверены следующие операции.

- Регистрация, вход, получение данных пользователя и отзыв токена через Djoser.
- Создание, просмотр, изменение и удаление записей всех десяти ресурсов.
- Вложенные ответы, пять аналитических запросов и ведомость успеваемости.
- Ограничения оценок и периодов, изменения и удаление связанных записей.
- Повторная загрузка учебных данных и одновременное составление расписания.

После применения миграций 10 таблиц и 44 столбца сверены со схемой DBML. Проверены типы столбцов и допустимость `NULL`.

На запущенном сервере проверены регистрация, вход, получение данных текущего пользователя, отзыв токена и пять аналитических запросов. PDF проверен для классов с полными оценками, с пропусками и без учеников. В Django Admin открыты формы всех десяти моделей. Отдельно проверена многостраничная ведомость с 40 учениками, 20 предметами и длинными названиями.

Практика 3.1 запущена дважды на PostgreSQL. После повторного запуска в базе остались 7 владельцев, 6 автомобилей, 7 удостоверений и 14 записей о владении. Практика 3.2 проверена запросами к API на SQLite. Проверены вложенные ответы, методы `POST`, `PUT`, `PATCH`, `DELETE` и ошибки HTTP 400 и 404.

Для проверки использовались Python 3.13.3, Django 5.2.18, DRF 3.18.3, Djoser 2.3.5 и ReportLab 4.4.9.

## Вывод

В ходе работы изучены запросы Django ORM и разработка REST API средствами Django REST Framework. В практических работах выполнены выборки и агрегация данных об автовладельцах и реализовано API для воинов. Для варианта "Завуч школы" описана модель данных в PostgreSQL, реализованы операции CRUD, вложенные ответы, пять запросов по варианту и формирование ведомости в PDF. Регистрация и вход настроены через Djoser. Отчёт оформлен средствами MkDocs.

Работа защищается лично.
