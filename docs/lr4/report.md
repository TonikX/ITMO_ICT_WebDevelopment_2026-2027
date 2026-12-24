# Лабораторная работа №4 — Клиентская часть на Vue.js

**Студент:** Моломожнов Никита Владимирович  
**Группа:** к3340  
**Вариант:** 14 — Аэропорт

---

## 1. Цель работы

Реализовать клиентскую часть приложения «Аэропорт» средствами **Vue.js 3** с использованием **Vuetify**, настроить взаимодействие с серверной частью (Django REST Framework из ЛР3), настроить **CORS**, оформить документацию средствами **MkDocs**.

---

## 2. Стек

| Слой | Технологии |
|---|---|
| Frontend | Vue 3 (Composition API, `<script setup>`), Vite 8, Vue Router 4, Pinia, Vuetify 3, Axios, MDI Font |
| Backend | Django 6.1, Django REST Framework, Djoser, TokenAuthentication, `django-cors-headers` |
| БД | PostgreSQL |
| Документация | MkDocs (Material) |

---

## 3. Структура проекта

```text
laboratory_work_4/
└── airport_frontend/
    ├── src/
    │   ├── api/
    │   │   └── http.js                  # axios-инстанс + Authorization: Token
    │   ├── layouts/
    │   │   └── MainLayout.vue           # app-bar + navigation-drawer
    │   ├── router/
    │   │   └── index.js                 # маршруты + guard
    │   ├── stores/
    │   │   └── auth.js                  # Pinia: login / register / fetchMe / logout
    │   ├── views/
    │   │   ├── LoginView.vue
    │   │   ├── RegisterView.vue
    │   │   ├── ProfileView.vue
    │   │   ├── HomeView.vue
    │   │   ├── FlightsView.vue
    │   │   ├── AircraftView.vue
    │   │   ├── EmployeesView.vue
    │   │   ├── CrewsView.vue
    │   │   └── ReportsView.vue
    │   ├── App.vue
    │   └── main.js
    ├── vite.config.js
    └── package.json
```

---

## 4. Настройка CORS (ПР 4.3)

В `laboratory_work_3/django_project_molomozhnov/settings.py`:

### INSTALLED_APPS

```python
INSTALLED_APPS = [
    # ...
    "corsheaders",
]
```

### MIDDLEWARE

```python
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",   
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    # ...
]
```

### Настройки CORS

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

CORS_ALLOW_CREDENTIALS = True

CSRF_TRUSTED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
```

### Проверка

```bash
curl -i -H "Origin: http://localhost:5173" http://localhost:8000/admin/
```

В ответе:

```text
access-control-allow-origin: http://localhost:5173
access-control-allow-credentials: true
```

---

## 5. Авторизация и регистрация

Используется Djoser + TokenAuthentication.

### Axios-инстанс

`src/api/http.js`

```js
import axios from 'axios'

const http = axios.create({
  baseURL: 'http://localhost:8000',
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Token ${token}`
  return config
})

export default http
```

### Pinia-store auth

`src/stores/auth.js`

```js
export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(null)
  const isAuthenticated = computed(() => !!token.value)

  async function login(username, password) {
    const { data } = await http.post('/auth/token/login/', { username, password })
    token.value = data.auth_token
    localStorage.setItem('token', data.auth_token)
    await fetchMe()
  }

  async function register(payload) {
    await http.post('/auth/users/', payload)
  }

  async function fetchMe() {
    const { data } = await http.get('/auth/users/me/')
    user.value = data
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
  }

  return { token, user, isAuthenticated, login, register, fetchMe, logout }
})
```

### Router-guard

```js
router.beforeEach((to) => {
  const auth = useAuthStore()
  if (!to.meta.public && !auth.isAuthenticated) return '/login'
  if (to.meta.public && auth.isAuthenticated) return '/home'
})
```

---

## 6. Интерфейсы (вариант 14 — Аэропорт)

### 6.1. Авторизация — LoginView.vue

- Поля: `username`, `password`.
- `POST /auth/token/login/` → сохраняется `auth_token` в `localStorage`.
- После логина — `fetchMe()` → `/home`.
- При ошибке — `v-alert` с текстом от Django.

### 6.2. Регистрация — RegisterView.vue

- Поля: `username`, `email`, `password`.
- `POST /auth/users/` → `POST /auth/token/login/` → `/home`.

### 6.3. Личный кабинет — ProfileView.vue

- `GET /auth/users/me/` — `id`, `username`, `email`.
- Смена пароля: `POST /auth/users/set_password/` с `current_password`, `new_password`.

### 6.4. Главная — HomeView.vue

Сводка из 4 аналитических запросов:

| Блок | Эндпоинт | Формат |
|---|---|---|
| Самолёты в ремонте | `/analytics/aircraft-in-repair/` | `{"aircraft_in_repair": 1}` |
| Недозагруженные рейсы | `/analytics/underfilled-routes/` | `{"percent_threshold": 50, "routes": [{"route": 2, "count": 1}]}` |
| Сотрудники по компаниям | `/analytics/company-employees/` | `[{"company__name": "Аэрофлот", "count": 3}]` |
| Самый частый маршрут | `/analytics/aircraft-most-frequent-route/` | `{"SSJ-100": {"route_id": 1, "flights_count": 1}}` |

Для подписи маршрута используются справочники `/routes/` и `/airports/`.

### 6.5. Рейсы — FlightsView.vue

CRUD расписания:

- `flight_number`
- `route` (select)
- `aircraft` (select)
- `crew` (select)
- `departure_dt`
- `arrival_dt`
- `tickets_sold`

Эндпоинты:

```http
GET /api/airport/flights/
POST /api/airport/flights/
PUT /api/airport/flights/<id>/
DELETE /api/airport/flights/<id>/
```

Даты: `datetime-local` → `toIso()` добавляет секунды и `+00:00` (требование DRF DateTimeField).

### 6.6. Самолёты — AircraftView.vue

Поля:

- `register_number`
- `aircraft_type` (select)
- `company` (select)
- `seats`
- `speed`
- `status` (`operational` / `repair`)

Статус отображается через `v-chip` (зелёный / оранжевый).

CRUD через `/api/airport/aircrafts/`.

### 6.7. Сотрудники — EmployeesView.vue

Поля:

- `full_name`
- `birth_date`
- `education`
- `experience_years`
- `passport_data`
- `company`
- `employment_status`
- `hire_date`
- `fire_date`

Кнопка «Уволить» → PATCH с `employment_status: "fired"` и `fire_date: сегодня`.

CRUD через `/api/airport/employees/`.

### 6.8. Экипажи — CrewsView.vue

- Список экипажей (`v-expansion-panels`).
- Участники берутся из `/api/airport/crew-members/` (фильтр по crew).
- Добавление: `POST /api/airport/crew-members/` с `{ crew, employee, role }`.
- Роли: Пилот, Второй пилот, Бортпроводник, Стюард, Техник.
- Удаление участника и экипажа.

### 6.9. Отчёты — ReportsView.vue

Все 6 аналитических эндпоинтов:

- «Самолёты в ремонте» — число.
- «Недозагруженные рейсы» — таблица «Маршрут → недозагруженных рейсов».
- «Сотрудники по компаниям».
- «Самый частый маршрут».
- «Самолёты по типам» (`company-aircrafts-report`).
- «Свободные места рейса» — select рейса + `GET /analytics/flights/<id>/free-seats/` + прогресс-бар загрузки.

---

## 7. Таблица эндпоинтов

Базовый префикс: `http://localhost:8000`

| Метод | URL | Интерфейс |
|---|---|---|
| POST | `/auth/users/` | Регистрация |
| POST | `/auth/token/login/` | Авторизация |
| POST | `/auth/token/logout/` | Выход |
| GET | `/auth/users/me/` | Личный кабинет |
| POST | `/auth/users/set_password/` | Смена пароля |
| GET, POST | `/api/airport/flights/` | Рейсы |
| GET, PUT, PATCH, DELETE | `/api/airport/flights/<id>/` | Рейсы |
| GET, POST | `/api/airport/aircrafts/` | Самолёты |
| GET, PUT, PATCH, DELETE | `/api/airport/aircrafts/<id>/` | Самолёты |
| GET, POST | `/api/airport/employees/` | Сотрудники |
| GET, PUT, PATCH, DELETE | `/api/airport/employees/<id>/` | Сотрудники |
| GET, POST | `/api/airport/crews/` | Экипажи |
| GET, PUT, PATCH, DELETE | `/api/airport/crews/<id>/` | Экипажи |
| GET, POST | `/api/airport/crew-members/` | Экипажи |
| DELETE | `/api/airport/crew-members/<id>/` | Экипажи |
| GET | `/api/airport/analytics/aircraft-in-repair/` | Главная / Отчёты |
| GET | `/api/airport/analytics/underfilled-routes/` | Главная / Отчёты |
| GET | `/api/airport/analytics/company-employees/` | Главная / Отчёты |
| GET | `/api/airport/analytics/aircraft-most-frequent-route/` | Главная / Отчёты |
| GET | `/api/airport/analytics/company-aircrafts-report/` | Отчёты |
| GET | `/api/airport/analytics/flights/<id>/free-seats/` | Отчёты |

---

## 8. Запуск

### Backend (ЛР3)

```bash
cd students/к3340/Molomozhnov_Nikitaя/laboratory_work_3
source venv/bin/activate
pip install -r requirements.txt     
python manage.py migrate
python manage.py runserver 8000
```

### Frontend (ЛР4)

```bash
cd students/к3340/Molomozhnov_Nikita/laboratory_work_4/airport_frontend
npm install
npm run dev
```

Открыть: http://localhost:5173.

---

## 9. Проверка

1. Зарегистрироваться на `/register`.
2. Войти на `/login`.
3. Создать справочники (компании, типы самолётов, аэропорты, маршруты) через Django Admin или API.
4. В `/aircrafts` добавить самолёт, переключить статус `repair`.
5. В `/employees` добавить сотрудника, «уволить».
6. В `/crews` создать экипаж, добавить участников с ролями.
7. В `/flights` создать рейс с маршрутом, бортом, экипажем, датами.
8. В `/reports` выбрать рейс — проверить свободные места; проверить недозагруженные рейсы.
9. В `/profile` сменить пароль.

---

## 10. Полезные ссылки

- Vue 3: https://vuejs.org
- Vuetify: https://vuetifyjs.com
- Vue Router: https://router.vuejs.org
- Pinia: https://pinia.vuejs.org
- Djoser: https://djoser.readthedocs.io
- django-cors-headers: https://github.com/adamchainz/django-cors-headers
