# ЛР4. Клиентская часть средствами Vue.js

**Вариант 8** — рекламное агентство, интерфейс менеджера отдела маркетинга.
Клиентская часть реализована на Vue 3 и взаимодействует с REST API из ЛР3.

## Цель работы

Получить практические навыки разработки клиентской части веб-приложения
и её взаимодействия с REST API, а также настроить CORS и подключить
библиотеку UI-компонентов.

## Используемые технологии

- Vue 3 (Options API), Vite;
- Vue Router;
- Vuetify 3;
- Axios;
- Django REST Framework, Djoser, TokenAuthentication (backend ЛР3).

## Настройка CORS

В `laboratory_work_3/lab3_project/settings.py` добавлены приложение
`corsheaders`, middleware `corsheaders.middleware.CorsMiddleware` (до
`CommonMiddleware`) и разрешённые origin-адреса Vite:

```python
CORS_ALLOWED_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
]
```

Пакет `django-cors-headers` добавлен в `requirements.txt`. Запросы с заголовком
`Authorization` проходят preflight, так как этот заголовок входит в стандартный
список `CORS_ALLOW_HEADERS`.

## Запуск

Backend:

```powershell
cd students/K3340/laboratory_works/Subagio_Satrio/laboratory_work_3
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Frontend:

```powershell
cd students/K3340/laboratory_works/Subagio_Satrio/laboratory_work_4
npm install
npm run dev
```

Адрес API задаётся переменной `VITE_API_URL` (по умолчанию
`http://localhost:8000`).

Тестовые учётные записи после `seed_data`:

| Логин | Пароль | Роль |
|---|---|---|
| `manager` | `pass12345` | менеджер |
| `admin` | `admin12345` | администратор |
| `executor` | `pass12345` | исполнитель |

Для изменения данных нужны права менеджера или администратора. Зарегистрированный
через форму пользователь получает роль `client` и доступ только на чтение —
так настроены права в ЛР3.

## Авторизация

Используется токен Djoser. После `POST /auth/token/login/` токен сохраняется в
`localStorage` и добавляется к каждому запросу:

```
Authorization: Token <auth_token>
```

При выходе вызывается `POST /auth/token/logout/`, токен удаляется из
`localStorage`. Маршрут личного кабинета защищён навигационным guard-ом.

## Реализованные интерфейсы

### Главная страница

Маршрут `/`. Показывает общую информацию об агентстве, количество неоплаченных
платёжных поручений, количество и сумму заявок за текущий месяц, навигацию по
разделам и последние заявки.

Используемые эндпоинты: `GET /api/services/`, `GET /api/orders/`,
`GET /api/payment-orders/`.

### Авторизация и регистрация

- `/login` — вход по логину и паролю (`POST /auth/token/login/`);
- `/register` — создание учётной записи (`POST /auth/users/`).

### Личный кабинет

Маршрут `/profile`. Просмотр и изменение ФИО, телефона и e-mail
(`GET/PATCH /auth/users/me/`), смена пароля (`POST /auth/users/set_password/`),
выход из системы.

### Прайс-лист услуг

Маршрут `/services`. Номенклатура услуг с фильтрацией по коду, названию и виду
услуги, показом единицы измерения, цены и активности. Данные:
`GET /api/services/`, `GET /api/service-types/`.

### Детали услуги

Маршрут `/services/:id`. Код, вид услуги, единица измерения, цена и список
материалов, необходимых для выполнения услуги (`GET /api/services/{id}/`).

### Справочники

Маршрут `/directories`. Вкладки:

- виды услуг (`/api/service-types/`);
- единицы измерения (`/api/units/`);
- материалы (`/api/materials/`);
- услуги прайс-листа (`/api/services/`), включая изменение полей услуги;
- состав услуги — добавление и удаление материалов через
  `/api/service-materials/`.

### Заказчики

Маршрут `/clients`. Просмотр, поиск, добавление и редактирование организаций
(название, контактное лицо, телефон, e-mail). Кнопка «История» загружает заявки
заказчика через `GET /api/orders/?client={id}`.

### Исполнители

Маршрут `/executors`. Список сотрудников с контактными данными, добавление,
редактирование и деактивация через `PATCH /api/executors/{id}/` (`is_active`).

### Заявки

Маршруты `/orders` и `/orders/:id`.

- список заявок с фильтрами по заказчику, статусу и периоду;
- создание заявки (`POST /api/orders/`);
- редактирование заявки (`PATCH /api/orders/{id}/`);
- позиции заявки: услуга, исполнитель, объём работ, цена за единицу
  (`POST/PATCH/DELETE /api/order-items/`);
- итоговая стоимость рассчитывается сервером по позициям.

### Платёжные поручения

Маршрут `/payments`. Выписка поручения по заявке (`POST /api/payment-orders/`),
отметка об оплате (`PATCH /api/payment-orders/{id}/` с `paid_date`), список
поручений за период с заказчиком, услугами и состоянием оплаты.

### Выполненные работы

Маршрут `/completed-works`. Список оплаченных работ с датой оплаты, заказчиком,
кодом услуги и фамилией исполнителя. Фильтр по периоду:
`GET /api/analytics/completed-works/?date_from=...&date_to=...`.

### Аналитика

Маршрут `/analytics`.

- заявки каждого заказчика за выбранный период
  (`GET /api/analytics/client-orders/`);
- исполнители с количеством выполненных заявок и суммой работ
  (`GET /api/analytics/executor-workload/`).

### Отчёты

Маршрут `/reports`. Отчёт об объёме и стоимости работ, выполненных всеми
исполнителями за выбранный квартал:
`GET /api/analytics/quarterly-report/?year=...&quarter=...`.
Предусмотрена печать отчёта.

## Структура клиентской части

```
laboratory_work_4/
├── src/
│   ├── api.js              # axios, автодобавление токена, обход пагинации
│   ├── auth.js             # состояние авторизации
│   ├── format.js           # форматирование сумм, статусы, ошибки
│   ├── router/index.js     # маршруты и guard
│   ├── components/
│   │   └── DirectoryCrud.vue
│   └── views/              # 15 представлений
├── .env.example
├── .gitignore
├── package.json
└── vite.config.js
```

## Проверка

```powershell
cd laboratory_work_4
npm run build
```

Проверка backend:

```powershell
cd ../laboratory_work_3
python manage.py test agency --settings=lab3_project.settings_test
```

## Скриншоты

![Главная страница](../images/lr4/lr4-01-home.png)

![Авторизация](../images/lr4/lr4-02-login.png)

![Регистрация](../images/lr4/lr4-03-register.png)

![Прайс-лист услуг](../images/lr4/lr4-04-services.png)

![Детали услуги](../images/lr4/lr4-05-service-detail.png)

![Справочники](../images/lr4/lr4-06-directories.png)

![Заказчики](../images/lr4/lr4-07-clients.png)

![Исполнители](../images/lr4/lr4-08-executors.png)

![Заявки](../images/lr4/lr4-09-orders.png)

![Заявка с позициями](../images/lr4/lr4-10-order-detail.png)

![Платёжные поручения](../images/lr4/lr4-11-payments.png)

![Выполненные работы](../images/lr4/lr4-12-completed-works.png)

![Аналитика](../images/lr4/lr4-13-analytics.png)

![Квартальный отчёт](../images/lr4/lr4-14-reports.png)

Личный кабинет и диалоги редактирования требуют авторизации, поэтому на скриншотах
показаны интерфейсы просмотра; для проверки редактирования войдите под учётной
записью `manager` / `pass12345`.
