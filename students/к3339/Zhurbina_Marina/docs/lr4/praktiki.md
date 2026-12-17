# ЛР4. Практики 4.2 и 4.3

## Практика 4.2 — введение во Vue.js

Проект: `laboratory_work_4/practice_4_2/vue-project`, создан генератором
`create-vue` (JavaScript, Vue Router; TypeScript, Pinia, тесты не
использовались). Установлены зависимости и Axios.

Выполнено по методичке:

1. Компонент `src/components/Hello.vue` и маршрут `/hi` — первый компонент
   (template / script / style).
2. Представление `src/views/Warriors.vue`, компоненты
   `src/components/WarriorList.vue` (вывод списка через `v-for`, данные через
   props) и `src/components/WarriorForm.vue` (форма создания с `v-model`,
   событие `created` через `$emit`, состояние `saving`, вывод ошибок), маршрут
   `/warriors`.
3. Учебный backend «воины» из репозитория
   `ITMO_ICT_WebDevelopment_Examples/example_2310` поднят локально на
   `localhost:8000` (виртуальное окружение, Django 5.2, отдельные файлы
   `practice_settings.py` и `practice_urls.py`, применены исходные миграции).

Результат: список воинов загружается с сервера (`GET /warriors/list/`,
пагинация `count`/`results`), форма создаёт воина (`POST /warrior/create1`,
статус 201), после чего список обновляется событием `created`. Сборка
`npm run build` проходит без ошибок.

## Практика 4.3 — настройка CORS

Клиент (Vite, порт 5173) и сервер (Django, порт 8000) — разные origin
(разные порты), поэтому браузер блокирует межсайтовые запросы согласно
Same-Origin Policy. В проекте ЛР3 настроен пакет `django-cors-headers`:

```python
INSTALLED_APPS = [
    # ...
    "corsheaders",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    # ... остальные middleware ...
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
]
```

Проверки:

1. Preflight-запрос `OPTIONS /api/rooms/` с `Origin: http://localhost:5173`
   возвращает 200 и заголовки `Access-Control-Allow-Origin`,
   `Access-Control-Allow-Methods` (GET, POST, PATCH, PUT, DELETE),
   `Access-Control-Allow-Headers` (в том числе `authorization`).
2. Ответы на запросы с разрешённого origin содержат
   `Access-Control-Allow-Origin: http://localhost:5173`.
3. Запрос с постороннего origin не получает CORS-заголовок — браузер такой
   сайт не пустит.
4. Без токена API отвечает 401 — CORS не заменяет аутентификацию.
