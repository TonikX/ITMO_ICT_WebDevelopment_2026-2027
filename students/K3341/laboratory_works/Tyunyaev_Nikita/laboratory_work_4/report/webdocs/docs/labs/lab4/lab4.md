# Лабораторная работа №4: Клиентская часть приложения средствами Vue.js

**Студент:** Тюняев Никита  
**Группа:** K3341  
**Номер в журнале:** 34  
**Вариант:** 14 — «Аэропорт» (клиентское SPA для серверного API ЛР3)  

---

## 1. Цель работы и стек технологий

**Цель:** освоить разработку одностраничных клиентских веб-приложений (SPA) на базе Vue.js 3, организацию маршрутизации (`vue-router`), централизованное управление состоянием аутентификации (`Pinia`), взаимодействие с REST API (`Axios`), интеграцию с библиотекой UI-компонентов Vuetify 3 и настройку CORS на стороне Django REST Framework.

### Стек технологий
- **Фреймворк:** Vue 3.5 (Composition API `<script setup>`) + Vite 5
- **UI-библиотека:** Vuetify 3 + иконки `@mdi/font`
- **Роутинг:** Vue Router 4 (с navigation guards для авторизованных и гостевых маршрутов)
- **Состояние:** Pinia 2 (`useAuthStore`)
- **HTTP-клиент:** Axios 1.7 (request-интерцептор для автоматической подстановки `Authorization: Token ...`)
- **Backend API:** Django 4.2 + DRF + Djoser + `django-cors-headers` (ЛР3)

---

## 2. Архитектура взаимодействия Frontend и Backend

```mermaid
flowchart LR
    UI["Vue 3 + Vuetify 3 (Views)"] --> Router["Vue Router 4 (Guards)"]
    UI --> Store["Pinia (useAuthStore)"]
    Store --> Axios["Axios Client (Token Interceptor)"]
    UI --> Axios
    Axios -- "HTTP JSON + CORS (http://localhost:5173)" --> DRF["Django REST Framework + Djoser (http://localhost:8000)"]
    DRF --> DB[("PostgreSQL / SQLite")]
```

---

## 3. Структура клиентского проекта (`laboratory_work_4/frontend/`)

```text
frontend/
├── index.html
├── package.json
├── vite.config.js
├── Dockerfile
├── nginx.conf
├── .env.example
└── src/
    ├── main.js               # Подключение Pinia, Router, Vuetify 3 и темы airportLight
    ├── App.vue               # Каркас v-app, боковая панель v-navigation-drawer, шапка v-app-bar, snackbar
    ├── api/
    │   └── client.js         # Экземпляр Axios, интерцептор токена и методы API
    ├── stores/
    │   └── auth.js           # Состояние авторизации (token, user, login, register, updateProfile, changePassword, logout)
    ├── router/
    │   └── index.js          # Маршруты SPA и navigation guards
    └── views/
        ├── LoginView.vue         # Авторизация через Djoser
        ├── RegisterView.vue      # Регистрация нового пользователя
        ├── ProfileView.vue       # Редактирование профиля и смена пароля
        ├── DashboardView.vue     # Сводная аналитика (6 запросов Варианта 14 + отчёт по парку)
        ├── FlightsView.vue       # Рейсы, транзитные посадки (1:N) и допуски экипажа (M2M)
        ├── FleetView.vue         # Парк самолётов, статусы ремонта, авиакомпании (1:N)
        ├── EmployeesView.vue     # Персонал: поиск, приём на работу, увольнение и восстановление
        └── RoutesCrewsView.vue   # Маршруты (M2M типы ВС) и экипажи (M2M состав)
```

---

## 4. Реализованные интерфейсы и используемые эндпоинты API

### 4.1 Авторизация, регистрация и профиль пользователя
- **`LoginView.vue` (`/login`):** форма входа с валидацией, отображением ошибок сервера и быстрой подсказкой по демо-учёткам (`admin`, `dispatcher`). Использует `POST /auth/token/login/` и `GET /auth/users/me/`.
- **`RegisterView.vue` (`/register`):** регистрация нового сотрудника администрации/диспетчерской с выбором роли, телефона и отдела (`POST /auth/users/`) с автоматическим входом.
- **`ProfileView.vue` (`/profile`):** защищённый `requiresAuth` маршрут; позволяет изменять имя, фамилию, email, роль, телефон и отдел (`PATCH /auth/users/me/`) и менять пароль (`POST /auth/users/set_password/`).

### 4.2 Аналитика и отчётность (`DashboardView.vue`, `/`)
Реализует все аналитические запросы Варианта 14:
- **Карточки KPI:** количество бортов владельца (в строю / в ремонте), общее число бортов в ремонте, маршруты с низкой заполняемостью, число активных сотрудников.
- **Самая частая марка самолёта на маршруте:** выбор маршрута и вывод статистики (`GET /api/analytics/most-frequent-aircraft-type/?route_id=...`).
- **Недозаполненные маршруты (< XX%):** настраиваемый порог в процентах (`GET /api/analytics/underfilled-routes/?percent=...`).
- **Свободные места на рейс:** интерактивный выбор рейса с визуализацией загрузки на `v-progress-linear` (`GET /api/analytics/flight-seats/<id>/`).
- **Штат по авиакомпаниям и самолёты в ремонте:** `GET /api/analytics/airline-employees-count/`, `GET /api/analytics/aircrafts-in-repair/`.
- **Отчёт о парке компании-владельца по маркам:** детальная таблица с характеристиками и списком бортов (`GET /api/analytics/owner-fleet-report/`).

### 4.3 Рейсы, транзитные посадки и допуски (`FlightsView.vue`, `/flights`)
- Таблица рейсов на базе `GET /api/flights/nested/`.
- Диалог детализации рейса с просмотром, добавлением и удалением **транзитных посадок** (`1:N` — `/api/transit-stops/`), а также управлением **допусками членов экипажа** и отметками предполётного медосмотра (`M2M` — `/api/crew-admissions/`).
- Создание, редактирование количества проданных билетов и удаление рейсов (`/api/flights/`).

### 4.4 Парк самолётов и авиакомпании (`FleetView.vue`, `/fleet`)
- Фильтрация самолётов по статусу (`in_service`, `repair`, `decommissioned`), быстрая отправка борта в ремонт и возврат в эксплуатацию (`PATCH /api/aircrafts/<id>/`).
- Регистрация нового самолёта (`POST /api/aircrafts/`).
- Вкладка авиакомпаний с вложенными самолётами и кадровой сводкой (`GET /api/airlines/nested/`) и справочник типов ВС (`GET /api/aircraft-types/`).

### 4.5 Персонал и кадры (`EmployeesView.vue`, `/employees`)
- Поиск сотрудников по ФИО и паспорту (`GET /api/employees/?search=...`).
- Приём нового сотрудника (`POST /api/employees/`), увольнение (`POST /api/employees/<id>/fire/`) и восстановление в штате (`POST /api/employees/<id>/hire/`).

### 4.6 Маршруты и экипажи (`RoutesCrewsView.vue`, `/routes-crews`)
- Просмотр и создание маршрутов с множественным выбором допустимых типов самолётов (`M2M` — `/api/routes/nested/`, `POST /api/routes/`).
- Управление экипажами и их составом (`M2M through` — `/api/crews/nested/`, `POST /api/crew-members/`, `DELETE /api/crew-members/<id>/`).

---

## 5. Ключевой код: Axios-клиент и Pinia Store

```javascript
// src/api/client.js
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' }
})

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('airport_auth_token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})
```

```javascript
// src/router/index.js — защита маршрутов
router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (auth.token && !auth.user) {
    await auth.fetchMe()
  }
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.guestOnly && auth.isAuthenticated) {
    return { name: 'dashboard' }
  }
  return true
})
```

---

## 6. Запуск проекта (совместно с ЛР3)

### 1. Запуск Backend (ЛР3)
```bash
cd students/K3341/laboratory_works/Tyunyaev_Nikita/laboratory_work_3/airport_project
uv run python manage.py migrate
uv run python manage.py init_airport_data
uv run python manage.py runserver
```

### 2. Запуск Frontend (ЛР4)
```bash
cd students/K3341/laboratory_works/Tyunyaev_Nikita/laboratory_work_4/frontend
npm install
npm run dev
```

Приложение откроется на **`http://localhost:5173`** и будет взаимодействовать с backend на `http://localhost:8000`.
Для сборки production-версии:
```bash
npm run build
```
