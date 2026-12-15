# Практики 4.2 и 4.3

## Практика 4.2 — введение во Vue.js

Проект `practice_4_2` создан командой `npm create vue@latest` с Vue Router и без TypeScript. В него добавлены axios и Vuetify.

| Файл | Назначение |
|---|---|
| `src/components/Hello.vue` | Первый компонент, маршрут `/hi` |
| `src/views/Warriors.vue` | Страница воинов: загрузка списка, ошибки, форма и список |
| `src/components/WarriorList.vue` | Список воинов, принимает prop `warriors` |
| `src/components/WarriorForm.vue` | Форма создания; после успеха отправляет событие `created` |
| `src/router/index.js` | Маршруты `/hi` и `/warriors` |
| `src/main.js` | Подключение роутера и Vuetify (`createVuetify`) |

В методичке используется учебный сервер с адресами `/warriors/list/` и `/warrior/create1`. Вместо него клиент работает с собственным API из практики 3.2: `GET` и `POST` на `/api/warriors/`. Поэтому в форме расы из этой модели: Human, Asgardian, Mutated Human, Synthetic, Kree-Human Hybrid.

```js
async createWarrior() {
  await api.post('/warriors/', { name, race, level })
  this.warrior = emptyWarrior()
  this.$emit('created') // родитель Warriors.vue перезагружает список
}
```

Проверка: во вкладке Network видны `OPTIONS 200`, `POST /api/warriors/ 201` и `GET 200`, после чего новый воин появляется в списке. Команда `npm run build` проходит.

## Практика 4.3 — CORS

Клиент на `localhost:5173` и сервер на `localhost:8000` имеют разное происхождение (origin). Без CORS браузер не отдаёт клиенту ответы сервера. Настройка в сервере ЛР3 (`poultry_farm/config/settings.py`):

```python
INSTALLED_APPS = [..., "corsheaders", ...]
MIDDLEWARE = [
    ...,
    "corsheaders.middleware.CorsMiddleware",   # выше CommonMiddleware
    "django.middleware.common.CommonMiddleware",
    ...,
]
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "DJANGO_CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]
```

- `CORS_ALLOW_ALL_ORIGINS` не включён: разрешены только адреса Vite.
- Cookie не используются: токен передаётся в заголовке `Authorization`. Поэтому `CORS_ALLOW_CREDENTIALS` и настройка CSRF для клиента не нужны.
- CORS не заменяет авторизацию: без токена API всё равно отвечает `401`.

Проверка:

| Запрос | Ответ |
|---|---|
| `OPTIONS /api/chickens/` с `Origin: http://localhost:5173` | `200`, `Access-Control-Allow-Origin: http://localhost:5173`, заголовок `authorization` разрешён |
| `GET /api/chickens/` без токена | `401`, заголовок CORS есть, поэтому клиент видит ошибку авторизации |
| `OPTIONS` с чужого адреса | Заголовков CORS нет, браузер блокирует ответ |

Та же настройка добавлена в практику 3.2, чтобы с ней работал клиент практики 4.2.
