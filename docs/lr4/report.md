# Лабораторная работа №4. Клиентская часть ИС «Библиотека» (Vue 3 + Vuetify 3)

**Вариант 2 — Библиотека.** Реализация одностраничного веб-приложения (SPA) на Vue 3 с интеграцией к REST API лабораторной работы №3.

---

## 1. Цель работы и стек технологий

**Цель работы:** разработать клиентскую часть информационной системы «Библиотека» для взаимодействия с ранее реализованным серверным API (DRF + Djoser), обеспечив авторизацию по токену, ролевое разграничение интерфейса («Библиотекарь» / «Читатель»), CRUD-операции над сущностями предметной области, бизнес-операции жизненного цикла экземпляров, читателей и выдач, а также визуализацию аналитических выборок и месячного отчёта.

### Используемый стек

- **Vue 3** (Composition API, `<script setup>`) — реактивный фреймворк для построения интерфейсов.
- **Vite** — сборщик и dev-сервер с поддержкой переменных окружения (`VITE_API_BASE_URL`).
- **Vuetify 3** + `@mdi/font` — библиотека UI-компонентов в стиле Material Design с русской локализацией (`vuetify/locale`).
- **Vue Router 4** — клиентская маршрутизация, ленивая загрузка представлений и глобальные навигационные хуки (`beforeEach`).
- **Pinia** — централизованное управление состоянием аутентификации (`useAuthStore`) и глобальных уведомлений (`useNotifyStore`).
- **Axios** — HTTP-клиент с перехватчиком для автоматической подстановки токена `Authorization: Token <key>` и унифицированной обработкой ошибок DRF.
- **CORS (`django-cors-headers`)** — настройка междоменных запросов на серверной стороне ЛР3 (практическая работа 4.3).

---

## 2. Архитектура клиентской части

Клиентское приложение организовано по слоям с чётким разделением ответственности:

```mermaid
flowchart LR
    Views["views/\nСтраницы (10 экранов)"] --> Stores["stores/\nPinia (auth, notify)"]
    Views --> ApiLib["api/library.js\nМетоды предметного API"]
    Stores --> ApiLib
    ApiLib --> ApiClient["api/client.js\nAxios + Token Interceptor"]
    Router["router/index.js\nМаршруты и Guard"] --> Stores
    Router --> Layouts["layouts/AppLayout.vue\nНавигация и AppBar"]
    Layouts --> Views
    ApiClient -->|"HTTP / JSON\nAuthorization: Token"| Backend["DRF + Djoser API\n(ЛР3 :8001)"]
```

### Структура каталога `laboratory_work_4/src`

- `api/client.js` — экземпляр Axios (`baseURL` из `VITE_API_BASE_URL`), request-интерцептор для добавления заголовка `Authorization: Token <token>` и утилита `extractErrorMessage(err)` для форматирования ошибок валидации DRF на русском языке.
- `api/library.js` — именованные функции-обёртки над всеми эндпоинтами Djoser и REST API ЛР3 (аутентификация, залы, книги, экземпляры, движения, читатели, выдачи, отчёты).
- `stores/auth.js` — Pinia-хранилище `useAuthStore`: хранение токена в `localStorage`, загрузка профиля `GET /auth/users/me/`, вычисляемые свойства `isAuthenticated`, `isLibrarian`, `fullName`, а также действия `init`, `login`, `register`, `fetchMe`, `updateProfile`, `changePassword`, `logout`.
- `stores/notify.js` — Pinia-хранилище `useNotifyStore` для глобальных всплывающих уведомлений (`v-snackbar`) об успешных операциях и ошибках API.
- `router/index.js` — конфигурация маршрутов с метаданными (`requiresAuth`, `guestOnly`, `librarianOnly`) и глобальным navigation guard.
- `plugins/vuetify.js` — инициализация Vuetify 3, подключение иконок MDI, русской локали и академической цветовой палитры (`primary: '#1E3A5F'`, `secondary: '#4A6FA5'`, `accent: '#B7791F'`).
- `layouts/AppLayout.vue` — адаптивный каркас приложения с боковым меню (`v-navigation-drawer`), верхней панелью (`v-app-bar`) с отображением ФИО, роли пользователя и кнопкой выхода.
- `views/` — 10 компонентов страниц, реализующих 8 функциональных интерфейсов системы.
- `src/README.md` — краткое описание модульной структуры клиентской части.

---

## 3. Настройка CORS на сервере (Практическая работа 4.3)

Поскольку клиентское приложение запускается на `http://localhost:5173`, а серверное API — на `http://127.0.0.1:8001`, в проекте ЛР3 (`laboratory_work_3/library_project/settings.py`) подключён пакет `django-cors-headers`:

```python
INSTALLED_APPS = [
    # ...
    "corsheaders",
    "rest_framework",
    "rest_framework.authtoken",
    "djoser",
    # ...
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    # ...
]

CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in env("CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    if origin.strip()
]
```

Middleware `CorsMiddleware` размещён в верхней части списка `MIDDLEWARE` (до `CommonMiddleware`), что обеспечивает корректную обработку preflight-запросов `OPTIONS` и возврат заголовка `Access-Control-Allow-Origin` для Vite dev-сервера.

---

## 4. Реализованные интерфейсы

| № | Интерфейс | Маршруты | Компоненты (`src/views/`) | Доступ | Используемые эндпоинты ЛР3 |
|---|---|---|---|---|---|
| 1 | **Авторизация** | `/login` | `LoginView.vue` | Гости | `POST /auth/token/login/`, `GET /auth/users/me/` |
| 2 | **Регистрация** | `/register` | `RegisterView.vue` | Гости | `POST /auth/users/`, `POST /auth/token/login/`, `GET /auth/users/me/` |
| 3 | **Личный кабинет** | `/profile` | `ProfileView.vue` | Все авторизованные | `GET / PATCH /auth/users/me/`, `POST /auth/users/set_password/`, `GET /api/reports/reader-books/` |
| 4 | **Книги и экземпляры** | `/books`, `/books/:id` | `BooksView.vue`, `BookDetailView.vue` | Просмотр — все; CRUD и операции с фондом — библиотекарь | `GET/POST/PATCH/DELETE /api/books/`, `GET /api/books/{id}/halls/`, `GET /api/copies/`, `POST /api/copies/receive/`, `POST /api/copies/{id}/transfer/`, `POST /api/copies/{id}/write-off/`, `GET /api/movements/` |
| 5 | **Читальные залы** | `/halls`, `/halls/:id` | `HallsView.vue`, `HallDetailView.vue` | Просмотр — все; CRUD — библиотекарь | `GET/POST/PATCH/DELETE /api/halls/`, `GET /api/halls/{id}/readers/`, `GET /api/copies/` |
| 6 | **Читатели** | `/readers` | `ReadersView.vue` | Только библиотекарь | `GET /api/readers/`, `PATCH /api/readers/{id}/`, `POST /api/readers/enroll/`, `POST /api/readers/{id}/renew/`, `POST /api/readers/{id}/transfer-hall/`, `POST /api/readers/{id}/exclude/`, `POST /api/readers/exclude-overdue/` |
| 7 | **Выдача и возврат книг** | `/loans` | `LoansView.vue` | Читатель — только свои выдачи; библиотекарь — все операции | `GET /api/loans/`, `POST /api/loans/issue/`, `POST /api/loans/{id}/return/`, `POST /api/loans/{id}/mark-lost/` |
| 8 | **Отчёты и выборки** | `/reports` | `ReportsView.vue` | Только библиотекарь | `GET /api/reports/reader-books/`, `overdue-readers/`, `rare-book-holders/`, `under-20/`, `education-stats/`, `monthly/` |

### Подробное описание экранов

1. **Авторизация (`/login`):** форма входа по логину и паролю с клиентской валидацией, подсказкой с тестовыми учётными записями (`librarian / lib12345` и `ivanov / reader123`) и переходом на регистрацию. После получения токена загружается профиль пользователя и выполняется переход на `/books`.
2. **Регистрация (`/register`):** форма создания нового пользователя (`username`, `password` с проверкой совпадения, `last_name`, `first_name`, `middle_name`, `email`, `phone`). После успешной регистрации выполняется автоматический вход и редирект в личный кабинет (`/profile`).
3. **Личный кабинет (`/profile`):**
   - редактирование учётных данных (`first_name`, `last_name`, `middle_name`, `email`, `phone`) через `PATCH /auth/users/me/`;
   - смена пароля (`current_password`, `new_password`, подтверждение) через `POST /auth/users/set_password/`;
   - при наличии привязанного читательского билета (`user.reader_card`) отображаются его реквизиты (номер билета, текущий зал, статус, образование, учёная степень) и актуальный список книг на руках (`GET /api/reports/reader-books/`).
4. **Книги и экземпляры (`/books`, `/books/:id`):**
   - каталог с поиском (`search`), фильтрацией по разделу (`section`) и году издания (`year`), сортировкой (`ordering`) и таблицей изданий; библиотекарь может создавать, редактировать (включая смену шифра) и удалять книги;
   - карточка книги отображает библиографические данные, распределение экземпляров по читальным залам (`GET /api/books/{id}/halls/`) и таблицу физических экземпляров со статусами (`В зале` / `На руках` / `Списан`); библиотекарю доступны приём нового экземпляра в зал, перевод между залами, списание и просмотр журнала движений экземпляра (`GET /api/movements/`).
5. **Читальные залы (`/halls`, `/halls/:id`):**
   - список читальных залов с поиском, индикатором заполненности мест (`current_readers_count / capacity`), количеством экземпляров фонда и CRUD-операциями для библиотекаря;
   - карточка зала содержит вкладки «Закреплённые читатели» (`GET /api/halls/{id}/readers/`) и «Экземпляры в зале» с переходами на карточки книг.
6. **Читатели (`/readers`, только библиотекарь):**
   - реестр читательских билетов с поиском и фильтрами по образованию, наличию учёной степени и статусу активности;
   - запись нового читателя (`POST /api/readers/enroll/`), редактирование анкетных данных (`PATCH /api/readers/{id}/`), перерегистрация с опциональной сменой номера билета (`renew`), перевод в другой читальный зал (`transfer-hall`), индивидуальное исключение (`exclude`), массовое исключение не перерегистрированных более года (`exclude-overdue`), а также просмотр истории регистраций (`memberships`) и закреплений за залами (`hall_assignments`).
7. **Выдача и возврат книг (`/loans`):**
   - для читателя отображается раздел «Мои выдачи» в режиме просмотра с фильтрацией по статусу;
   - для библиотекаря — полный журнал выдач с фильтрами (Все / Открытые / Просроченные > 1 мес. / Возвращены / Утрачены), поиском, диалогом выдачи книги (`issueLoan` с выбором активного читателя и доступного экземпляра) и действиями по открытым выдачам: возврат (`returnLoan`) и атомарная фиксация утраты со списанием экземпляра (`markLoanLost`).
8. **Отчёты и выборки (`/reports`, только библиотекарь):**
   - 6 вкладок, полностью покрывающих требования варианта 2:
     1. *Книги у читателя* — выбор читателя и таблица закреплённых за ним книг;
     2. *Должники (> 1 мес.)* — список просроченных выдач;
     3. *Редкие книги (≤ 2 экз.)* — держатели изданий, число экземпляров которых в библиотеке не превышает двух;
     4. *Читатели младше 20 лет* — счётчик на текущую дату и список читателей;
     5. *Образование и учёная степень* — визуальное распределение процентов по уровням образования и доле читателей с учёной степенью (`v-progress-linear`);
     6. *Месячный отчёт* — выбор года и месяца, сводка новых записей по залам и ежедневная таблица числа книг и читателей по каждому залу и итого.

---

## 5. Ключевые фрагменты кода

### HTTP-клиент и интерцептор авторизации (`src/api/client.js`)

```javascript
import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8001',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
})

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers = config.headers || {}
      config.headers.Authorization = `Token ${token}`
    }
    return config
  },
  (error) => Promise.reject(error),
)
```

### Хранилище аутентификации (`src/stores/auth.js`)

```javascript
export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('auth_token') || null,
    user: null,
    loading: false,
    initialized: false,
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token && state.user),
    isLibrarian: (state) => Boolean(state.user?.is_librarian),
    fullName: (state) => { /* ФИО или username */ },
  },
  // actions: init(), login(), register(), fetchMe(), updateProfile(), changePassword(), logout()
})
```

### Защита маршрутов (`src/router/index.js`)

```javascript
router.beforeEach(async (to) => {
  const auth = useAuthStore()

  if (!auth.initialized) {
    await auth.init()
  }

  const requiresAuth = to.matched.some((record) => record.meta.requiresAuth)
  const guestOnly = to.matched.some((record) => record.meta.guestOnly)
  const librarianOnly = to.matched.some((record) => record.meta.librarianOnly)

  if (requiresAuth && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }

  if (guestOnly && auth.isAuthenticated) {
    return { name: 'books' }
  }

  if (librarianOnly && !auth.isLibrarian) {
    return { name: 'books' }
  }

  return true
})
```

---

## 6. Запуск и проверка работы

1. Запустить сервер ЛР3 на порту `8001` (с PostgreSQL через `docker compose up -d` или в автономном режиме `USE_SQLITE=1`), выполнить `migrate` и `seed`.
2. В каталоге `students/K3341/Murashov_Nikita/laboratory_work_4` выполнить:
   ```powershell
   copy .env.example .env
   npm install
   npm run dev
   ```
3. Открыть `http://localhost:5173` и проверить оба сценария:
   - вход под библиотекарем (`librarian / lib12345`) — доступны все разделы, CRUD и 6 отчётов;
   - вход под читателем (`ivanov / reader123`) — разделы `/readers` и `/reports` скрыты и защищены router guard, в `/loans` и `/profile` отображаются только собственные данные читателя.
4. Для проверки production-сборки выполнить `npm run build`.

---

## Выводы

В ходе лабораторной работы №4 разработана полноценная клиентская часть ИС «Библиотека» на базе Vue 3, Vite, Vuetify 3, Pinia, Vue Router 4 и Axios, интегрированная с REST API лабораторной работы №3 по протоколу HTTP с поддержкой CORS и токенной аутентификации Djoser. Реализованы все 8 интерфейсов с учётом ролевой модели доступа, интерактивной валидацией форм, обратной связью через глобальные уведомления и полной поддержкой бизнес-операций и аналитических отчётов варианта 2.
