# Практическая работа 4.3. Настройка CORS

## Зачем нужен CORS

Клиент на Vue работает на `http://localhost:5173`, а Django — на `http://127.0.0.1:8000`.
Это разные источники (origin), поэтому браузер блокирует ответы API, если сервер
не разрешил их явно заголовком `Access-Control-Allow-Origin`.

Перед запросами с заголовком `Authorization` или с телом JSON браузер отправляет
предварительный запрос `OPTIONS` (preflight) и проверяет, разрешены ли метод и заголовки.

## 1. Установка

```bash
pip install django-cors-headers
```

## 2. settings.py

```python
INSTALLED_APPS = [
    # ...
    'corsheaders',
    'rest_framework',
    # ...
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',   # как можно выше, до CommonMiddleware
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    # ...
]

CORS_ALLOWED_ORIGINS = os.environ.get(
    'CORS_ALLOWED_ORIGINS',
    'http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173',
).split(',')
```

- `5173` — dev-сервер Vite (`npm run dev`), `4173` — предпросмотр сборки (`npm run preview`).
- Список можно переопределить в `.env` переменной `CORS_ALLOWED_ORIGINS`.
- Заголовок `Authorization` входит в список разрешённых по умолчанию, поэтому
  токен Djoser передаётся без дополнительной настройки.
- `CORS_ALLOW_ALL_ORIGINS = True` не используется: доступ открыт только адресам клиента.

Для `warriors_project` из практики 3.2 выполнены те же шаги
(`practice_4_2/warriors_project/warriors_project/settings.py`): `corsheaders`
в `INSTALLED_APPS`, `CorsMiddleware` первым в `MIDDLEWARE` и тот же список `CORS_ALLOWED_ORIGINS`.

## 3. Проверка

Предварительный запрос с разрешённого адреса:

```bash
curl -i -X OPTIONS http://127.0.0.1:8000/api/rooms/ \
     -H "Origin: http://localhost:5173" \
     -H "Access-Control-Request-Method: GET" \
     -H "Access-Control-Request-Headers: authorization"
```

```http
HTTP/1.1 200 OK
access-control-allow-origin: http://localhost:5173
access-control-allow-headers: accept, authorization, content-type, user-agent, x-csrftoken, x-requested-with
access-control-allow-methods: DELETE, GET, OPTIONS, PATCH, POST, PUT
access-control-max-age: 86400
```

Запрос с чужого адреса (`Origin: http://evil.com`) возвращается **без** заголовка
`access-control-allow-origin`, и браузер не отдаст ответ странице.
