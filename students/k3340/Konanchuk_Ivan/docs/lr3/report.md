# ЛР3. Учёт заказов на 3D-печать

## Цель работы

Я выбрал индивидуальную тему «Учёт заказов на 3D-печать». Клиент загружает 3D-модель с её габаритами и параметрами печати, выбирает материал и тираж, а оператор подбирает подходящий принтер и записывает, сколько экземпляров получилось при каждом запуске. Я реализовал REST API на Django REST Framework, подключил PostgreSQL и добавил вход по токену через Djoser. Практики 3.1 и 3.2 разобрал в конце отчёта.

## Технологии

| Что | Версия | Зачем |
|-----|--------|-------|
| Python | 3.12.10 | язык проекта |
| Django | 5.2.19 | модели, миграции и транзакции |
| Django REST Framework | 3.18.3 | сериализация и HTTP API |
| Djoser | 2.3.5 | регистрация и вход по токену |
| PostgreSQL | 18.3 | хранение заказов и блокировка строк |
| psycopg | 3.3.9 | подключение Django к PostgreSQL |
| python-dotenv | 1.2.4 | чтение локальных настроек |

## Структура проекта

```text
laboratory_work_3/
  manage.py
  print_studio/
    settings.py, urls.py, wsgi.py
  orders/
    models.py, migrations/
    permissions.py, serializers.py
    views.py, reports.py
    tests.py, test_api.py, test_reports.py, test_concurrency.py
  .env.example
  requirements.txt
  README.md
```

## Модель данных

![ER-диаграмма](er-diagram.svg)

*Рис. 1. ER-диаграмма в нотации IDEF1X*

| Модель | Какие данные я в ней храню |
|---|---|
| User (Django) | Учётная запись. Один пользователь может выступать владельцем 3D-моделей, клиентом и оператором в разных заказах |
| PartModel | 3D-модель и спецификация детали: владелец, название, формат файла (`STL`, `OBJ`, `3MF`), ссылка на файл, габариты в мм, толщина слоя и заполнение |
| Material | Уникальное название материала, например PLA |
| Printer | Уникальное название принтера, три размера рабочей области в мм и скорость в мм/с |
| PrintOrder | Клиент, назначенный оператор, статус, время создания и завершения |
| PrintOrderItem | Позиция заказа: ссылка на заказ, 3D-модель (`PartModel`), материал и нужное количество |
| PrintJob | Запуск принтера для конкретной позиции, время окончания печати и число годных экземпляров |

Для связи M:N между заказом и материалом я использовал промежуточную модель `PrintOrderItem`. Каждая позиция ссылается на конкретную 3D-модель `PartModel` и материал `Material`. Одну и ту же 3D-модель можно заказывать повторно или печатать из разных материалов, а один и тот же материал может встречаться в нескольких позициях одного заказа. Поэтому пары `(order_id, material_id)` и `(order_id, part_model_id)` могут повторяться. Вот поле из `orders/models.py`:

```python
    materials = models.ManyToManyField(
        Material, through="PrintOrderItem", related_name="orders", verbose_name="Материалы",
    )
```

В `CheckConstraint` я задал ограничения на сами данные. В названиях и ссылках на файлы должен быть хотя бы один непробельный символ. Для `PartModel` проверяются допустимый формат (`STL`, `OBJ`, `3MF`), положительные габариты, толщина слоя от `0.01` до `1.00` мм и заполнение от `0` до `100%`. Размеры и скорость принтера, а также тираж позиции положительны, а число годных экземпляров в запуске может быть нулём. Для нового заказа оператор и время завершения пусты. У заказа в работе оператор уже есть. У завершённого заполнены оба поля, причём время завершения не раньше создания.

При удалении заказа `CASCADE` удаляет его позиции. Если для позиции уже есть запуск, `PROTECT` сохраняет позицию и останавливает удаление заказа. Тем же правилом защищены использованная 3D-модель, материал, принтер с запусками и пользователи, на которых ссылаются заказы или 3D-модели. Кроме того, параметры `PartModel` нельзя редактировать, пока на неё ссылается хотя бы одна позиция заказа, чтобы история печати не расходилась с исходной спецификацией. Группу «Операторы» я добавил отдельной миграцией после создания таблиц.

## Запуск и настройка

Я создал отдельную базу PostgreSQL для ЛР3 и взял имена переменных из `.env.example`. В PowerShell из каталога `laboratory_work_3` подготовил окружение и запустил сервер:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

В локальном `.env` я указал ключ Django, имя базы, пользователя, пароль, адрес и порт PostgreSQL. После этого применил миграции и запустил API:

```powershell
python manage.py migrate
python manage.py runserver
```

Для выдачи роли я сначала зарегистрировал пользователя `operator`, затем добавил его в группу из второго терминала:

```powershell
python manage.py shell -c "from django.contrib.auth.models import Group, User; User.objects.get(username='operator').groups.add(Group.objects.get(name='Операторы'))"
```

## Авторизация и роли

После регистрации Djoser выдаёт токен по логину и паролю. В следующих запросах я передаю его в заголовке `Authorization: Token <auth_token>`. Статус сотрудника Django сам по себе не даёт доступа к печати. Проверка в `orders/permissions.py` обращается к группе:

```python
OPERATORS_GROUP_NAME = "Операторы"


def is_operator(user):
    return user.is_authenticated and user.groups.filter(name=OPERATORS_GROUP_NAME).exists()
```

Для `GET /api/auth/users/me/` я дополнил стандартный сериализатор Djoser. Так клиент может узнать свою роль сразу после входа.

```python
class CurrentUserSerializer(UserSerializer):
    is_operator = serializers.SerializerMethodField()

    class Meta(UserSerializer.Meta):
        fields = ("id", "username", "email", "is_operator")

    def get_is_operator(self, obj):
        return is_operator(obj)
```

| Действие | Клиент | Оператор |
|---|---|---|
| Посмотреть 3D-модели | Свои | Все |
| Добавить 3D-модель | Да | Да |
| Изменить или удалить 3D-модель | Свою, пока не используется в заказах | То же правило владельца |
| Посмотреть материалы | Да | Да |
| Изменить справочники, посмотреть принтеры | Нет | Да |
| Посмотреть заказы, позиции и материалы | Свои | Все |
| Изменить состав или удалить заказ | Свой новый, без запусков | То же правило владельца |
| Взять новый заказ | Нет | Да |
| Записать запуск или завершить заказ | Нет | Только взятый им заказ |
| Посмотреть журнал запусков и отчёты | Нет | Да |

## Эндпоинты API

| Метод | Адрес | Что передать | Результат |
|---|---|---|---|
| POST | /api/auth/users/ | username и password | 201, учётная запись |
| POST | /api/auth/token/login/ | username и password | 200, auth_token |
| GET | /api/auth/users/me/ | Заголовок с токеном | 200, id, username, email, is_operator |
| POST | /api/auth/users/set_password/ | Заголовок с токеном, current_password и new_password | 204 |
| POST | /api/auth/token/logout/ | Заголовок с токеном | 204, токен удалён |

Тело запроса передаётся в JSON. Формат заголовка авторизации: `Authorization: Token <auth_token>`.

| Метод | Адрес | Кто и что получает | Успех |
|---|---|---|---|
| GET, POST | `/api/part-models/` | Клиент видит свои 3D-модели, оператор видит все. Добавить модель может любой вошедший пользователь | 200, 201 |
| GET, PUT, PATCH, DELETE | `/api/part-models/<id>/` | Просмотр для владельца или оператора. Изменяет и удаляет владелец, пока модель не используется в заказах | 200, 204 при удалении |
| GET, POST | `/api/materials/` | Список материалов для вошедших пользователей. Добавляет оператор | 200, 201 |
| GET, PUT, PATCH, DELETE | `/api/materials/<id>/` | Просмотр материала. Изменяет и удаляет оператор | 200, 204 при удалении |
| GET, POST | `/api/printers/` | Оператор смотрит список или добавляет принтер | 200, 201 |
| GET, PUT, PATCH, DELETE | `/api/printers/<id>/` | Оператор смотрит, меняет или удаляет принтер | 200, 204 при удалении |
| GET, POST | `/api/orders/` | Клиент видит свои заказы, оператор видит все. Новый заказ создаётся от имени вошедшего пользователя | 200, 201 |
| GET | `/api/orders/<id>/` | Карточка для владельца или оператора. Оператор также видит запуски каждой позиции | 200 |
| PUT, PATCH, DELETE | `/api/orders/<id>/` | Владелец заменяет весь список позиций или удаляет новый заказ без запусков | 200, 204 при удалении |
| GET | `/api/orders/<id>/items/` | Владелец или оператор получает позиции вместе со спецификацией 3D-модели (`part_model`), ID материала и количеством | 200 |
| GET | `/api/orders/<id>/materials/` | Владелец или оператор получает материалы без повторов | 200 |
| POST | `/api/orders/<id>/take/` | Оператор берёт новый заказ | 200 |
| GET, POST | `/api/orders/<id>/jobs/` | Список запусков видит любой оператор. Запуск записывает оператор, взявший заказ, с проверкой габаритов принтера | 200, 201 |
| POST | `/api/orders/<id>/complete/` | Назначенный оператор завершает полностью напечатанный заказ | 200 |
| GET | `/api/reports/orders-by-status/` | Оператор получает число заказов по статусам | 200 |
| GET | `/api/reports/orders-by-material/` | Оператор получает число заказов по каждому материалу | 200 |
| GET | `/api/reports/printed-items/` | Оператор получает число годных экземпляров по материалам | 200 |
| GET | `/api/reports/avg-completion-time/` | Оператор получает среднее время выполнения в часах | 200 |

Для списка заказов доступен фильтр `?status=new`, `in_progress` или `completed`. Для каждого отчёта нужны `start` и `end`, например `?start=2026-11-01&end=2026-12-01`. Начало входит в период, конец исключён. Даты без часового пояса отсчитываются по Москве.

Ошибки API: `400` — неверные поля, габариты 3D-модели больше области печати принтера, статус фильтра или границы периода, `401` — отсутствующий или недействительный токен, `403` — недостаточно прав, `404` — объект не найден. Код `409` означает конфликт с текущими данными, например повторное взятие заказа, лишний экземпляр, изменение или удаление 3D-модели, которая уже используется в заказе, либо попытку удалить используемый материал или принтер.

### Регистрация и вход

Для примера я взял клиента `ivan` и оператора `operator`. Ниже показан один заказ. Идентификаторы, время и токен служат примером.

| Запрос | Тело | Ответ |
|---|---|---|
| POST `/api/auth/users/` | `{"username":"ivan","password":"Klen-3D-72!x"}` | 201 · `{"email":"","username":"ivan","id":1}` |
| POST `/api/auth/token/login/` | `{"username":"ivan","password":"Klen-3D-72!x"}` | 200 · `{"auth_token":"<токен клиента>"}` |
| GET `/api/auth/users/me/` | Только заголовок с токеном | 200 · `{"id":1,"username":"ivan","email":"","is_operator":false}` |

### Загрузка 3D-моделей и заказ с двумя деталями из PLA

Пусть в справочниках уже есть материал PLA с ID 1 и принтер MK4 (250×210×220 мм) с ID 1. Сначала клиент добавляет две 3D-модели через `POST /api/part-models/` (ID 1 — «Корпус», STL, 80×60×40 мм; ID 2 — «Крышка», 3MF, 80×60×15 мм):

```json
{
  "name": "Корпус",
  "file_format": "STL",
  "file_url": "models/case.stl",
  "width_mm": 80,
  "depth_mm": 60,
  "height_mm": 40,
  "layer_height_mm": "0.20",
  "infill_percent": 20
}
```

Затем в `POST /api/orders/` клиент передаёт две позиции со ссылками на свои 3D-модели:

```json
{
  "items": [
    {
      "part_model_id": 1,
      "material_id": 1,
      "quantity": 2
    },
    {
      "part_model_id": 2,
      "material_id": 1,
      "quantity": 1
    }
  ]
}
```

Сервер отвечает `201 Created`. На этом шаге оператор ещё не назначен и обе позиции имеют нулевой счётчик:

```json
{
  "id": 1,
  "client_id": 1,
  "client_username": "ivan",
  "operator_id": null,
  "operator_username": null,
  "status": "new",
  "created_at": "2026-11-01T09:00:00+03:00",
  "completed_at": null,
  "items": [
    {
      "id": 1,
      "material_id": 1,
      "quantity": 2,
      "part_model": {
        "id": 1,
        "name": "Корпус",
        "file_format": "STL",
        "file_url": "models/case.stl",
        "width_mm": 80,
        "depth_mm": 60,
        "height_mm": 40,
        "layer_height_mm": "0.20",
        "infill_percent": 20
      },
      "material_name": "PLA",
      "printed_qty": 0
    },
    {
      "id": 2,
      "material_id": 1,
      "quantity": 1,
      "part_model": {
        "id": 2,
        "name": "Крышка",
        "file_format": "3MF",
        "file_url": "models/lid.3mf",
        "width_mm": 80,
        "depth_mm": 60,
        "height_mm": 15,
        "layer_height_mm": "0.16",
        "infill_percent": 30
      },
      "material_name": "PLA",
      "printed_qty": 0
    }
  ]
}
```

В `orders/views.py` я блокирую задействованные 3D-модели, проверяю их владельца и сохраняю заказ вместе со всеми позициями в одной транзакции. Если хотя бы одна позиция некорректна, в базе не появится пустого заказа.

```python
    @transaction.atomic
    def create(self, request):
        payload = OrderInputSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        items = payload.validated_data["items"]
        lock_and_check_part_models(items, request.user)
        order = PrintOrder.objects.create(client=request.user)
        save_items(order, items)
        return self.card(order, status=201)
```

### Взятие заказа и печать частями

Оператор отправляет `POST /api/orders/1/take/` с телом `{}`. Ответ — `200`, та же карточка заказа. Изменившиеся поля:

```json
{"operator_id":2,"operator_username":"operator","status":"in_progress"}
```

Внутри транзакции я блокирую строку заказа перед проверкой статуса. Второй оператор дождётся первого и получит `409`. Фрагмент метода `take`:

```python
    def take(self, request, pk):
        order = get_object_or_404(PrintOrder.objects.select_for_update(), pk=pk)
        if order.status != PrintOrder.Status.NEW or order.operator_id is not None:
            raise Conflict("Заказ уже взят в работу.")
        order.status = PrintOrder.Status.IN_PROGRESS
        order.operator = request.user
        order.save(update_fields=["status", "operator"])
        return self.card(order)
```

При записи запуска и завершении заказа оба обработчика с `@transaction.atomic` вызывают одну функцию. Блокировка сохраняется до выхода из транзакции:

```python
def active_order(pk, user):
    order = get_object_or_404(PrintOrder.objects.select_for_update(), pk=pk)
    if order.status != PrintOrder.Status.IN_PROGRESS:
        raise Conflict("Заказ должен быть в работе.")
    if order.operator_id != user.pk:
        raise PermissionDenied("Заказ взял другой оператор.")
    return order
```

Первый запуск корпуса не дал годных деталей. При записи запуска система дополнительно проверяет, что габариты 3D-модели помещаются в рабочую область выбранного принтера (иначе вернётся `400`). Я записываю неудачный запуск через `POST /api/orders/1/jobs/`:

```json
{"item_id":1,"printer_id":1,"printed_at":"2026-11-01T09:10:00+03:00","printed_qty":0}
```

Ответ `201` сохраняет результат попытки в журнале:

```json
{"id":1,"item_id":1,"part_model_id":1,"part_name":"Корпус","printer_id":1,"printer_name":"MK4","printed_at":"2026-11-01T09:10:00+03:00","printed_qty":0}
```

Дальше я повторяю тот же POST с указанными ниже значениями. Оба корпуса получаются на разных запусках.

| Время по Москве 1 ноября | item_id | printed_qty | Результат |
|---|---:|---:|---|
| 09:20 | 1 | 1 | 201, готов первый корпус |
| 09:30 | 1 | 1 | 201, готов второй корпус |
| 09:40 | 2 | 1 | 201, готова крышка |

Если после второго корпуса отправить ещё один годный экземпляр для первой позиции, ответ будет `409`:

```json
{"detail":"Число годных экземпляров превышает заказанное количество."}
```

До печати крышки запрос `POST /api/orders/1/complete/` с телом `{}` тоже возвращает `409`:

```json
{"detail":"Для завершения необходимо напечатать все позиции в заказанном количестве."}
```

После печати крышки тот же запрос возвращает `200`. В карточке обеих позиций `printed_qty` равен заказанному количеству. Поля завершения в примере:

```json
{"status":"completed","completed_at":"2026-11-01T10:00:00+03:00"}
```

### Позиции и материалы одного заказа

Перед выдачей вложенных данных я проверяю, что запрос пришёл от владельца или оператора. В методе `materials` убираю повторы на уровне ORM:

```python
    @action(detail=True)
    def items(self, request, pk):
        order = self.visible_order(request, pk)
        items = order.items.select_related("part_model").order_by("id")
        return Response({"id": order.pk, "status": order.status, "items": ItemSerializer(items, many=True).data})

    @action(detail=True)
    def materials(self, request, pk):
        order = self.visible_order(request, pk)
        materials = order.materials.distinct().order_by("id")
        return Response({"id": order.pk, "status": order.status, "materials": MaterialSerializer(materials, many=True).data})
```

У `GET /api/orders/1/items/` в ответе `200` видны две позиции с их 3D-моделями:

```json
{
  "id": 1,
  "status": "completed",
  "items": [
    {
      "id": 1,
      "material_id": 1,
      "quantity": 2,
      "part_model": {
        "id": 1,
        "name": "Корпус",
        "file_format": "STL",
        "file_url": "models/case.stl",
        "width_mm": 80,
        "depth_mm": 60,
        "height_mm": 40,
        "layer_height_mm": "0.20",
        "infill_percent": 20
      }
    },
    {
      "id": 2,
      "material_id": 1,
      "quantity": 1,
      "part_model": {
        "id": 2,
        "name": "Крышка",
        "file_format": "3MF",
        "file_url": "models/lid.3mf",
        "width_mm": 80,
        "depth_mm": 60,
        "height_mm": 15,
        "layer_height_mm": "0.16",
        "infill_percent": 30
      }
    }
  ]
}
```

У `GET /api/orders/1/materials/` ответ `200` содержит PLA один раз:

```json
{"id":1,"status":"completed","materials":[{"id":1,"name":"PLA"}]}
```

### Отчёты за период

Для всех четырёх GET-запросов я задал `?start=2026-11-01&end=2026-12-01`. Это интервал `[start, end)` по Москве. Заказ ровно в полночь 1 ноября входит в выборку, заказ ровно в полночь 1 декабря относится к следующему периоду. Для подсчёта заказов я фильтрую по созданию, для готовых деталей и длительности — по завершению. В `orders/reports.py` число заказов по материалу считается с `distinct=True`:

```python
@report_view
def orders_by_material(start, end):
    created = Q(orders__created_at__gte=start, orders__created_at__lt=end)
    materials = Material.objects.annotate(orders_count=Count("orders", filter=created, distinct=True))
    return {"materials": list(materials.order_by("id").values("id", "name", "orders_count"))}
```

Если в базе только заказ из примера, ответы будут такими (везде `200`):

**GET `/api/reports/orders-by-status/`**

```json
{
  "period": {
    "start": "2026-11-01T00:00:00+03:00",
    "end": "2026-12-01T00:00:00+03:00"
  },
  "statuses": [
    {
      "status": "new",
      "count": 0
    },
    {
      "status": "in_progress",
      "count": 0
    },
    {
      "status": "completed",
      "count": 1
    }
  ],
  "total": 1
}
```

**GET `/api/reports/orders-by-material/`**

```json
{
  "period": {
    "start": "2026-11-01T00:00:00+03:00",
    "end": "2026-12-01T00:00:00+03:00"
  },
  "materials": [
    {
      "id": 1,
      "name": "PLA",
      "orders_count": 1
    }
  ]
}
```

**GET `/api/reports/printed-items/`**

```json
{
  "period": {
    "start": "2026-11-01T00:00:00+03:00",
    "end": "2026-12-01T00:00:00+03:00"
  },
  "materials": [
    {
      "id": 1,
      "name": "PLA",
      "printed_qty": 3
    }
  ]
}
```

**GET `/api/reports/avg-completion-time/`**

```json
{
  "period": {
    "start": "2026-11-01T00:00:00+03:00",
    "end": "2026-12-01T00:00:00+03:00"
  },
  "completed_orders_count": 1,
  "avg_completion_hours": 1.0
}
```

От первого заказа в 09:00 до завершения в 10:00 прошёл час. Если завершённых заказов за период нет, среднее равно `null`. Материалы без заказов остаются в отчётах с нулём.

## Проверка работы

Я запустил тесты командой `python manage.py test orders -v 2` на отдельной тестовой базе PostgreSQL 18.3. Результат прогона:

```text
Ran 31 tests in 8.317s

OK
```

Я проверил ограничения моделей (включая формат файла, габариты, толщину слоя и заполнение `PartModel`), каскадное удаление, защиту связанных записей, вход и выход по токену, права обеих ролей, запрет печати на слишком маленьком принтере и весь путь от загрузки 3D-модели и создания заказа до завершения. В тесте замены позиций ошибка во второй строке оставляет прежний состав заказа целиком.

В четырёх конкурентных тестах два оператора берут один заказ, два запроса записывают последний экземпляр, завершение приходит одновременно с записью запуска, а удаление 3D-модели конкурирует с созданием заказа. Для отчётов я проверил пустой период, неверные даты и обе границы по Москве. Например, заказ, созданный до начала периода и завершённый ровно на левой границе, даёт готовые детали за этот период, но не увеличивает число созданных заказов.

## Практики 3.1 и 3.2

### Практика 3.1. Запросы Django ORM

Для этой практики я продолжил проект `practical_works/simple_django_web_project/django_project_konanchuk/`. В модели `Ownership` добавил имя обратной связи `ownerships` со стороны машины и владельца. Затем выполнил `python manage.py migrate` и `python practice_3_1.py` в окружении ЛР3. Скрипт создаёт шесть владельцев с удостоверениями и шесть машин. Через `get_or_create` он повторно находит те же записи.

Цвет хранится у машины, а дата начала владения — у связи. Поэтому для двух фильтров я использовал разные пути. У Олега две красные машины, и `distinct()` оставляет его в списке один раз.

```python
Car.objects.filter(brand="Toyota")
CarOwner.objects.filter(first_name="Олег")
owner = CarOwner.objects.order_by("?").first()
DriverLicense.objects.filter(owner_id=owner.pk).order_by("issue_date", "pk").first()
CarOwner.objects.filter(cars__color="Красный").distinct()
CarOwner.objects.filter(ownerships__start_date__year__gte=2010).distinct()
```

Для всей таблицы я применил `aggregate`, а для счётчика по каждому владельцу или марке — `annotate`. У владельца может быть несколько удостоверений. Чтобы при сортировке он занимал одну строку, я сначала вычисляю самую раннюю дату для каждого владельца.

```python
DriverLicense.objects.aggregate(value=Min("issue_date"))
Ownership.objects.filter(car__model="Camry").aggregate(value=Max("start_date"))
CarOwner.objects.annotate(cars_count=Count("cars", distinct=True))
Car.objects.values("brand").annotate(count=Count("id")).order_by("brand")
CarOwner.objects.annotate(first_issue=Min("licenses__issue_date")).order_by("first_issue", "pk").distinct()
```

Вывод скрипта на SQLite после миграций (ID случайного владельца может меняться):

```text
В базе владельцев: 6, автомобилей: 6, удостоверений: 6, связей владения: 10
Toyota: Toyota Camry (П001ОР78), Toyota Corolla (П003ОР78)
Водители с именем Олег: Орлов Олег
Удостоверение владельца 6: 3100000005
Владельцы красных машин: Олег, Анна, Вера
Начало владения с 2010: Иван, Анна, Лев, Вера
Первое удостоверение: 2000-06-01
Последнее начало владения Camry: 2013-01-01
Машин у владельцев: Олег 3, Ирина 1, Иван 2, Анна 1, Лев 2, Вера 1
Машин по маркам: Ford 1, Honda 1, Kia 1, Skoda 1, Toyota 2
По дате удостоверения: Олег, Ирина, Иван, Анна, Лев, Вера
```

### Практика 3.2. Воины, профессии и навыки

В `practical_works/warriors_project/` я сделал отдельный проект DRF на SQLite. У `Profession` есть название и описание, у `Skill` — название. В `Warrior` я храню расу, имя, уровень и необязательную профессию. Связь M:N проходит через `SkillOfWarrior`, потому что два воина могут владеть одним навыком на разных уровнях.

| Метод | Адрес | Что делает |
|---|---|---|
| GET | `/war/skills/` | Все навыки |
| POST | `/war/skills/create/` | Создаёт навык из `{"title":"Лук"}` или `{"skill":{"title":"Лук"}}` |
| POST | `/war/profession/create/` | Создаёт профессию |
| GET | `/war/warriors/professions/` | Список воинов с вложенной профессией |
| GET | `/war/warriors/skills/` | Список воинов с навыками и их уровнями |
| POST | `/war/warriors/create/` | Создаёт воина |
| GET, PUT, PATCH, DELETE | `/war/warriors/<id>/` | Карточка, полное и частичное обновление, удаление |

Для навыков я написал два обработчика `APIView`. Для создания профессии и воина взял `CreateAPIView`, а для карточки — `RetrieveUpdateDestroyAPIView`. Профессии загружаю через `select_related("profession")` за один SQL-запрос. Список с навыками клиент тоже получает за один HTTP-запрос. Внутри их два к базе: сначала воины, затем все связи с уровнями и названиями навыков через `Prefetch` и `select_related("skill")`.

Я прогнал `manage.py check` и `manage.py makemigrations --check --dry-run` в обеих практиках. Ошибок и новых миграций нет. В практике 3.1 прошёл один тест на повторное заполнение и ORM-запросы, а в практике 3.2 — два теста на все маршруты, включая оба формата создания навыка, замену данных и удаление воина.

## Выводы

Я реализовал учёт заказа от заявки клиента до последней годной детали. Раздельный учёт позиций и запусков позволил сохранить неудачную попытку и печатать тираж частями. На PostgreSQL я проверил, что два запроса не могут одновременно забрать один заказ или дважды записать последний экземпляр.
