# Лабораторная работа 4. Клиент клиники на React

**Студент:** Федорова Мария  
**Группа:** K3339  
**Вариант:** 10 — медицинская клиника

## Цель

На основе бэкенда третьей лабораторной работы реализован фронтенд на React. Экраны клиники сделаны на React и библиотеке Material UI и связаны с REST API.

## Что сделано

1. Практика 4.1 (базовый JavaScript) не сдаётся.
2. Практика 4.2 — компоненты, роутинг, список и форма. Клиент и API воинов лежат в `practice/practice_4_2`.
3. Практика 4.3 — CORS. Для клиники origin Vite разрешены в `backend/config/settings.py`. Для практики 4.2 — в настройках `practice/practice_4_2/backend`.
4. Реализованы экраны предметной области: врачи, медкарта, приёмы, оплата, аналитика.
5. Вход, регистрация и смена логина/пароля ходят в Djoser.
6. Экраны клиники ходят в REST API бэкенда.
7. Подключён Material UI: тема, панель навигации, каталог врачей, формы входа, регистрации и учётных данных.
8. Этот отчёт — страница MkDocs.

## Стек

| Слой         | Технологии                                     |
| ------------ | ---------------------------------------------- |
| Клиент       | React, Vite, React Router, axios, Material UI  |
| Сервер       | Django 6, DRF, Djoser (токен), drf-spectacular |
| База         | PostgreSQL, схема `clinic` в `tours_db`        |
| Документация | MkDocs                                         |

```text
Lr4/
├── backend/                 # API клиники и Swagger
├── frontend/                # клиент клиники на React и Material UI
├── practice/practice_4_2/   # практика 4.2: React-клиент и API воинов
├── practice/practice_4_3/   # практика 4.3: CORS
└── docs/                    # этот отчёт
```

## Экраны и эндпоинты

| Экран          | Маршрут         | Эндпоинты                                                                  |
| -------------- | --------------- | -------------------------------------------------------------------------- |
| Врачи          | `/`             | `GET /api/doctors/`                                                        |
| Карточка врача | `/doctors/:id`  | `GET /api/doctors/<id>/`                                                   |
| Пациенты       | `/patients`     | `GET/POST /api/patients/`                                                  |
| Приёмы         | `/appointments` | `GET/POST /api/appointments/`, `PATCH /api/appointments/<id>/pay/`         |
| Аналитика      | `/analytics`    | `GET /api/analytics/...`                                                   |
| Медкарта       | `/profile`      | `GET/POST /api/patients/`                                                  |
| Вход           | `/login`        | `POST /api/auth/token/login/`                                              |
| Регистрация    | `/register`     | `POST /api/auth/users/`                                                    |
| Учётные данные | `/account`      | `POST /api/auth/users/set_username/`, `POST /api/auth/users/set_password/` |

Токен хранится в `localStorage` и уходит заголовком `Authorization: Token <key>`.

Swagger: http://127.0.0.1:8000/api/swagger/

## Роли

| Логин     | Пароль       | Роль                |
| --------- | ------------ | ------------------- |
| `admin`   | `admin123`   | полный доступ       |
| `manager` | `manager123` | сотрудник           |
| `doctor`  | `doctor123`  | врач (ЛОР Смирнова) |
| `patient` | `patient123` | пациент (Петрова)   |

Гость видит каталог врачей. После регистрации можно оформить медкарту. Пациент видит свои приёмы и оплачивает их. Врач работает со своими пациентами. Сотрудник ведёт справочники и отчёты.

## CORS (практика 4.3)

Клиент и API — разные источники: `http://127.0.0.1:5173` и `http://127.0.0.1:8000`.

В `backend/config/settings.py`:

- приложение `corsheaders`;
- `CorsMiddleware` выше `CommonMiddleware`;
- `CORS_ALLOWED_ORIGINS` для `localhost` и `127.0.0.1` на портах 5173 и 5174.

`CORS_ALLOW_ALL_ORIGINS` не включён. Запросы с JSON проходят preflight (OPTIONS); в ответе должен быть `Access-Control-Allow-Origin`.

Для учебного клиента воинов те же настройки лежат в `practice/practice_4_2/backend`: origin `http://127.0.0.1:5175` и `http://localhost:5175`. Кратко это описано в `practice/practice_4_3/README.md`.

## Практика 4.2

Учебный клиент, не клиника. Сделан отдельно от основного проекта.

- `/hi` — первый компонент;
- `/warriors` — страница запрашивает `GET /api/warriors/`, форма делает `POST /api/warriors/`, список получает массив через props.

Запуск — в `practice/README.md`. Порт клиента 5175, API воинов 8001.

## Запуск клиники

```bash
source /path/to/.venv/bin/activate
cd students/k3339/Fedorova_Maria/Lr4/backend
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_clinic
python manage.py runserver
```

```bash
cd students/k3339/Fedorova_Maria/Lr4/frontend
npm install
npm run dev
```

Клиент: http://127.0.0.1:5173

```bash
cd students/k3339/Fedorova_Maria/Lr4
mkdocs serve
```

База — схема `clinic` в `tours_db`. Отдельный суперпользователь не нужен.
