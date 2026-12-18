# Лабораторная работа 4 — клиентская часть на Vue.js

Вариант 8 (рекламное агентство), интерфейс менеджера отдела маркетинга.
Клиентская часть работает с REST API из ЛР3.

## Стек

- Vue 3 + Vite
- Vue Router
- Vuetify 3
- Axios
- Backend: Django REST Framework + Djoser + TokenAuthentication (папка `../laboratory_work_3`)

## Запуск backend

```powershell
cd ../laboratory_work_3
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # укажите параметры PostgreSQL
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Тестовые учётные записи после `seed_data`:

| Логин | Пароль | Роль |
|---|---|---|
| `manager` | `pass12345` | менеджер |
| `admin` | `admin12345` | администратор |
| `executor` | `pass12345` | исполнитель |

Для редактирования справочников, заявок и платежей нужна роль `manager` или `admin`.
Пользователь, созданный через форму регистрации, получает роль `client` (только чтение) —
это ограничение прав из ЛР3.

CORS уже настроен в `lab3_project/settings.py`:

```python
CORS_ALLOWED_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
]
```

Если Vite запустился на другом порту, добавьте его origin и перезапустите Django.

## Запуск frontend

```powershell
cd laboratory_work_4
npm install
npm run dev
```

При необходимости создайте `.env` по образцу `.env.example` и укажите адрес backend:

```
VITE_API_URL=http://localhost:8000
```

Сборка: `npm run build`.

## Реализованные интерфейсы

| Интерфейс | Маршрут | Эндпоинты |
|---|---|---|
| Главная страница | `/` | `GET /api/services/`, `GET /api/orders/`, `GET /api/payment-orders/` |
| Авторизация | `/login` | `POST /auth/token/login/` |
| Регистрация | `/register` | `POST /auth/users/` |
| Личный кабинет | `/profile` | `GET/PATCH /auth/users/me/`, `POST /auth/users/set_password/`, `POST /auth/token/logout/` |
| Прайс-лист услуг | `/services` | `GET /api/services/`, `GET /api/service-types/` |
| Детали услуги | `/services/:id` | `GET /api/services/{id}/` |
| Справочники | `/directories` | CRUD `/api/service-types/`, `/api/units/`, `/api/materials/`, `/api/services/`, `/api/service-materials/` |
| Заказчики | `/clients` | CRUD `/api/clients/`, `GET /api/orders/?client={id}` |
| Исполнители | `/executors` | CRUD `/api/executors/` (деактивация через `PATCH is_active`) |
| Заявки | `/orders`, `/orders/:id` | CRUD `/api/orders/`, CRUD `/api/order-items/` |
| Платёжные поручения | `/payments` | CRUD `/api/payment-orders/`, `GET /api/orders/` |
| Выполненные работы | `/completed-works` | `GET /api/analytics/completed-works/` |
| Аналитика | `/analytics` | `GET /api/analytics/client-orders/`, `GET /api/analytics/executor-workload/` |
| Отчёты | `/reports` | `GET /api/analytics/quarterly-report/` |

Фильтры по датам и заказчикам выполняются на клиенте либо через query-параметры API
(`client`, `date_from`, `date_to`, `paid`, `year`, `quarter`).

## Структура

```
laboratory_work_4/
├── src/
│   ├── api.js              # axios + пагинация
│   ├── auth.js             # токен, текущий пользователь
│   ├── format.js           # форматирование и подписи статусов
│   ├── router/index.js
│   ├── components/
│   │   └── DirectoryCrud.vue
│   └── views/
│       ├── HomeView.vue
│       ├── LoginView.vue
│       ├── RegisterView.vue
│       ├── ProfileView.vue
│       ├── ServiceListView.vue
│       ├── ServiceDetailView.vue
│       ├── DirectoriesView.vue
│       ├── ClientListView.vue
│       ├── ExecutorListView.vue
│       ├── OrderListView.vue
│       ├── OrderDetailView.vue
│       ├── PaymentListView.vue
│       ├── CompletedWorksView.vue
│       ├── AnalyticsView.vue
│       └── ReportView.vue
├── .env.example
├── .gitignore
├── index.html
├── package.json
├── vite.config.js
└── README.md
```

## Авторизация

Токен Djoser хранится в `localStorage` и добавляется к запросам:

```
Authorization: Token <auth_token>
```

Маршрут `/profile` защищён навигационным guard-ом. При истёкшем токене пользователь
перенаправляется на страницу входа.
