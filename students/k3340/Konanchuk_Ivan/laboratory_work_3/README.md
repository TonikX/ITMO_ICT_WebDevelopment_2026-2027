# ЛР3. Учёт заказов на 3D-печать

## Запуск

Из папки `laboratory_work_3` в PowerShell выполните:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

В `.env` укажите полученный `SECRET_KEY` в одинарных кавычках и параметры отдельной базы PostgreSQL: `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`. База должна существовать, а её пользователь должен иметь право создавать таблицы.

```powershell
python manage.py migrate
python manage.py runserver
```

Зарегистрируйте будущего оператора с именем `operator` через API. Из второго терминала с активным окружением выдайте ему права. Группу создаёт миграция `0002_create_operators_group`.

```powershell
python manage.py shell -c "from django.contrib.auth.models import Group, User; User.objects.get(username='operator').groups.add(Group.objects.get(name='Операторы'))"
```

## Учётная запись

Djoser регистрирует пользователя и выдаёт токен. Поле `is_operator` в профиле показывает членство в группе «Операторы».

| Метод | Адрес | Что передать | Результат |
|---|---|---|---|
| POST | /api/auth/users/ | username и password | 201, учётная запись |
| POST | /api/auth/token/login/ | username и password | 200, auth_token |
| GET | /api/auth/users/me/ | Заголовок с токеном | 200, id, username, email, is_operator |
| POST | /api/auth/users/set_password/ | Заголовок с токеном, current_password и new_password | 204 |
| POST | /api/auth/token/logout/ | Заголовок с токеном | 204, токен удалён |

Тело запроса передаётся в JSON. Формат заголовка авторизации: `Authorization: Token <auth_token>`.

## Эндпоинты API

| Метод | Адрес | Кто и что получает | Успех |
|---|---|---|---|
| GET, POST | `/api/part-models/` | Клиент видит свои 3D-модели, оператор видит все. Новую модель может добавить любой вошедший пользователь | 200, 201 |
| GET, PUT, PATCH, DELETE | `/api/part-models/<id>/` | Просмотр для владельца или оператора. Изменяет и удаляет владелец, пока модель не используется в заказах | 200, 204 при удалении |
| GET, POST | `/api/materials/` | Список материалов для вошедших пользователей. Добавляет оператор | 200, 201 |
| GET, PUT, PATCH, DELETE | `/api/materials/<id>/` | Просмотр материала. Изменяет и удаляет оператор | 200, 204 при удалении |
| GET, POST | `/api/printers/` | Оператор смотрит список или добавляет принтер | 200, 201 |
| GET, PUT, PATCH, DELETE | `/api/printers/<id>/` | Оператор смотрит, меняет или удаляет принтер | 200, 204 при удалении |
| GET, POST | `/api/orders/` | Клиент видит свои заказы, оператор видит все. Новый заказ создаётся от имени вошедшего пользователя | 200, 201 |
| GET | `/api/orders/<id>/` | Карточка для владельца или оператора. Оператор также видит запуски каждой позиции | 200 |
| PUT, PATCH, DELETE | `/api/orders/<id>/` | Владелец заменяет весь список позиций или удаляет новый заказ без запусков | 200, 204 при удалении |
| GET | `/api/orders/<id>/items/` | Владелец или оператор получает позиции заказа вместе со спецификацией 3D-модели (`part_model`), ID материала и количеством | 200 |
| GET | `/api/orders/<id>/materials/` | Владелец или оператор получает материалы без повторов | 200 |
| POST | `/api/orders/<id>/take/` | Оператор берёт новый заказ | 200 |
| GET, POST | `/api/orders/<id>/jobs/` | Список запусков видит любой оператор. Запуск записывает оператор, взявший заказ | 200, 201 |
| POST | `/api/orders/<id>/complete/` | Назначенный оператор завершает полностью напечатанный заказ | 200 |
| GET | `/api/reports/orders-by-status/` | Оператор получает число заказов по статусам | 200 |
| GET | `/api/reports/orders-by-material/` | Оператор получает число заказов по каждому материалу | 200 |
| GET | `/api/reports/printed-items/` | Оператор получает число годных экземпляров по материалам | 200 |
| GET | `/api/reports/avg-completion-time/` | Оператор получает среднее время выполнения в часах | 200 |

Для списка заказов доступен фильтр `?status=new`, `in_progress` или `completed`. Для каждого отчёта нужны `start` и `end`, например `?start=2026-11-01&end=2026-12-01`. Начало входит в период, конец исключён. Даты без часового пояса отсчитываются по Москве.

Ошибки API: `400` — неверные поля, габариты 3D-модели больше области печати принтера, статус фильтра или границы периода, `401` — отсутствующий или недействительный токен, `403` — недостаточно прав, `404` — объект не найден. Код `409` означает конфликт с текущими данными, например повторное взятие заказа, лишний экземпляр, изменение или удаление 3D-модели, которая уже используется в заказе, либо попытку удалить используемый материал или принтер.

## Тесты

Тестовый пользователь PostgreSQL должен иметь право `CREATEDB`. Django создаёт отдельную тестовую базу и удаляет её после прогона.

```powershell
python manage.py test orders -v 2
```
