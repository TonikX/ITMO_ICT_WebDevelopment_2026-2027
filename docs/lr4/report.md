# Лабораторная работа № 4 — Реализация клиентской части средствами Vue.js

**Вариант 1:** Администратор гостиницы  
**Стек клиентской части:** Vue 3 (`<script setup>`), Vite, Vue Router 4, Vuetify 3, Axios  
**Серверная часть:** Django REST Framework, Djoser (Token Authentication), PostgreSQL (из ЛР3)

---

## 1. Настройка CORS на серверной части

Для взаимодействия SPA (`http://localhost:5173`) с сервером (`http://127.0.0.1:8000`) установлен пакет `django-cors-headers`. В `hotel_project/settings.py`:

- добавлено приложение `corsheaders` в `INSTALLED_APPS`;
- подключён `corsheaders.middleware.CorsMiddleware` перед `CommonMiddleware`;
- задан список `CORS_ALLOWED_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]`.

---

## 2. Архитектура клиентского приложения

Проект размещён в папке `students/K3339/Makogon_Nikita/lab_4` и разделён на слои:

- `src/api/client.js` — настроенный экземпляр Axios с автоматической подстановкой заголовка `Authorization: Token <token>`, перехватом ответа `401` и разбором ошибок валидации DRF/Djoser.
- `src/stores/auth.js` — реактивное состояние сессии пользователя (`token`, `user`, `login`, `register`, `logout`, `fetchMe`).
- `src/router/index.js` — маршрутизация SPA и навигационный гард `beforeEach`, перенаправляющий неавторизованных пользователей на `/login`.
- `src/plugins/vuetify.js` — конфигурация Vuetify 3, русской локали и иконок `@mdi/font`.
- `src/components/ConfirmDialog.vue` — переиспользуемый компонент диалога подтверждения (передача данных через `props`, уведомление родителя через `emits`).
- `src/views/` — страницы приложения по утверждённому перечню интерфейсов.

---

## 3. Реализованные интерфейсы и используемые эндпоинты

### Авторизация и регистрация (`/login`, `/register`)
Отдельные формы входа и регистрации с выводом ошибок валидации от Djoser. При входе токен сохраняется в `localStorage`.

- `POST /auth/users/` — регистрация пользователя;
- `POST /auth/token/login/` — получение токена аутентификации.

### Профиль пользователя (`/profile`)
Просмотр логина и e-mail, обновление адреса электронной почты, смена логина и пароля с подтверждением текущего пароля, выход с отзывом токена.

- `GET /auth/users/me/`, `PATCH /auth/users/me/`;
- `POST /auth/users/set_username/`, `POST /auth/users/set_password/`;
- `POST /auth/token/logout/`.

### Главная страница (`/`)
Оперативная сводка по гостинице: число свободных и всех номеров, количество текущих проживаний, число действующих сотрудников и быстрые переходы.

- `GET /api/analytics/free-rooms/`, `GET /api/stays/`, `GET /api/staff/`.

### Номерной фонд и справочники (`/rooms`)
Три вкладки: список номеров (с фильтром «Только свободные», статусом и CRUD), типы номеров и этажи с раскрытием вложенного списка комнат (`1:N`).

- `GET/POST/PATCH/DELETE /api/rooms/`, `/api/room-types/`, `/api/floors/`;
- `GET /api/room-types/with-rooms/`, `GET /api/floors/with-rooms/`, `GET /api/analytics/free-rooms/`.

### Клиенты (`/clients`)
Таблица гостей с поиском по фамилии, паспорту и месту жительства, CRUD-формы и модальная карточка с полной историей проживаний клиента (`M:M`).

- `GET /api/clients/with-stays/`, `POST/PATCH/DELETE /api/clients/`.

### Проживания (`/stays`)
Журнал заездов с фильтрами («Текущие», «Завершённые», «Все»), форма заселения с автоподстановкой тарифа из типа номера и отображением серверных проверок (вместимость, пересечение дат), а также выселение гостя с выбором даты.

- `GET/POST/PATCH/DELETE /api/stays/`;
- `POST /api/stays/<id>/check-out/`.

### Сотрудники (`/staff`)
Список служащих с фильтром по статусу, формы приёма и редактирования, мягкое увольнение с выбором даты и отображением числа автоматически снятых смен уборки.

- `GET/POST/PATCH/DELETE /api/staff/`;
- `POST /api/staff/<id>/dismiss/`.

### Расписание уборки (`/schedule`)
Два представления графика: матрица «Этажи × Дни недели» и карточки по сотрудникам (`M:M`), CRUD смен с проверкой конфликтов, а также форма справки «Кто убирал номер клиента».

- `GET/POST/PATCH/DELETE /api/schedules/`;
- `GET /api/staff/with-schedule/`;
- `GET /api/analytics/client-cleaner/`.

### Аналитика и квартальный отчёт (`/analytics`)
Четыре вкладки с параметрическими формами: квартальный отчёт (число номеров по этажам, клиенты и доход по каждому номеру, общий доход гостиницы), клиенты номера за период, прибывшие из заданного города и гости, проживавшие в те же дни.

- `GET /api/analytics/quarterly-report/`;
- `GET /api/analytics/room-clients/`;
- `GET /api/analytics/clients-by-city/`;
- `GET /api/analytics/same-period-clients/`.

---

## 4. Скриншоты интерфейса


![Авторизация](img/login.png)
![Сводка гостиницы](img/home.png)
![Номерной фонд](img/rooms.png)
![Проживания](img/stays.png)
![Расписание уборки](img/schedule.png)
![Квартальный отчёт](img/analytics.png)