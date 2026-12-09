# ЛР4. Клиентская часть на Vue.js

Титор Матвей, группа K3339, вариант 11 — «Биржа труда». Клиентские
интерфейсы согласованы с преподавателем (10 интерфейсов, см. таблицу ниже).

Стек: Vue 3 (Options API), Vue Router 4, Vuetify 3, axios, Vite.
Клиент — `students/K3339/laboratory_works/Titor_Matvey/laboratory_work_4`
(корень проекта — package.json, src/). Сервер — API из ЛР3 на
`http://127.0.0.1:8020/api/v1/`.

## Интерфейсы

| Интерфейс | Маршрут | Что делает |
|---|---|---|
| Авторизация | `/login` | вход, POST `/token/login/`, токен в localStorage |
| Регистрация | `/register` | POST `/users/` |
| Личный кабинет | `/profile` | GET/PATCH `/users/me/` |
| Главная | `/` | счётчики: открытые вакансии, соискатели, активные пособия |
| Вакансии | `/vacancies` | список с фильтрами (состояние, профессия) и поиском; CRUD в диалоге |
| Соискатели | `/applicants` | список; карточка соискателя + резюме (места работы) |
| Подбор вакансий | `/matching` | подбор подходящих вакансий, отметка предложенных |
| Пособия | `/benefits` | список + переключатель «только активные» + CRUD |
| Курсы | `/courses` | курсы, записи соискателей, проставление разрядов |
| Запросы и отчёты | `/reports` | 4 запроса из варианта (кнопками) |

Маршруты записи (`meta: { auth: true }`) без токена перенаправляют на `/login`.

## Взаимодействие с сервером

Единый axios-инстанс (`src/api.js`) с интерцептором: токен из localStorage
добавляется в каждый запрос заголовком `Authorization: Token <токен>`.

```js
const api = axios.create({
  baseURL: 'http://127.0.0.1:8020/api/v1/',
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})
```

### CORS (практика 4.3)

Чтобы браузер пускал запросы с клиента (порт 5173) на API (порт 8020),
в Django добавлен `django-cors-headers`:

```python
INSTALLED_APPS = [..., 'corsheaders']
MIDDLEWARE = ['corsheaders.middleware.CorsMiddleware', ...]
CORS_ALLOWED_ORIGINS = ['http://localhost:5173', 'http://127.0.0.1:5173']
```

## Примеры интерфейсов

### Вход в систему

![Вход](images/login.png)

### Список вакансий с фильтрами

![Вакансии](images/vacancies.png)

### Подбор вакансий соискателю

![Подбор](images/matching.png)

### Запросы и отчёты

![Отчёты](images/reports.png)

## Запуск

```bash
# сервер ЛР3 (порт 8020)
cd ../laboratory_work_3 && python manage.py runserver 127.0.0.1:8020

# клиент (порт 5173)
npm install
npm run dev
# открыть http://localhost:5173/
```

Сборка production-бандла: `npm run build`.

## Структура

```
laboratory_work_4/
├── index.html
├── package.json            # зависимости (vue, vue-router, vuetify, axios, vite)
├── vite.config.js
└── src/
    ├── main.js             # Vuetify + router
    ├── api.js              # axios с токеном
    ├── App.vue             # меню по ролям (гость / пользователь)
    ├── router/index.js     # маршруты + guard
    └── views/              # 10 интерфейсов
```
