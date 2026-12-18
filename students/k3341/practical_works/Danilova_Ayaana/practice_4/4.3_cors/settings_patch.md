# Практика 4.3 — настройка CORS

Настройка реализована в `../4.2_vue/backend/practice_settings.py`: приложение `corsheaders` включено, `CorsMiddleware` расположен выше `CommonMiddleware`, разрешены origin `localhost:5173` и `127.0.0.1:5173`. Зависимость указана в `../4.2_vue/backend/requirements.txt`.

Ниже — инструкция для переноса той же настройки в собственный backend ЛР3, если он будет создан отдельно.

Три правки в `settings.py` **твоего** проекта ЛР3 (не учебного example_2310):

## 1. Установка

```cmd
pip install django-cors-headers
```

## 2. Правки settings.py

```python
INSTALLED_APPS = [
    # ... все существующие приложения ...
    "corsheaders",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",   # ← САМЫМ ВЫСОКИМ, до CommonMiddleware
    # ... остальные существующие middleware ...
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",   # ← фактический адрес Vite из терминала npm run dev
]
```

Важно:
- `CorsMiddleware` должен стоять **выше** `CommonMiddleware` (лучше — первым).
- Если клиент открывается через `127.0.0.1:5173` — это **другой origin**,
  укажи его вместо/вдобавок к localhost.
- **Не** используй `CORS_ALLOW_ALL_ORIGINS = True` без необходимости.
  Если в старом проекте есть `CORS_ORIGIN_ALLOW_ALL` / `CORS_ALLOW_ALL_ORIGINS` — удали.

## 3. Проверка

1. Запусти Django (`manage.py runserver`) и Vue (`npm run dev`).
2. Открой приложение Vue, выполни запрос к API.
3. В DevTools → Network:
   - у GET-запроса статус 200 и заголовок ответа
     `Access-Control-Allow-Origin: http://localhost:5173`;
   - у POST с `Content-Type: application/json` сначала идёт preflight
     **OPTIONS** (тоже 200), затем сам POST;
   - в ответе POST тоже присутствует `Access-Control-Allow-Origin`.
4. Данные отображаются на странице — CORS настроен.

## 4. Если что-то не так

| Симптом | Причина |
|---|---|
| `blocked by CORS policy` на GET | не тот `CORS_ALLOWED_ORIGINS` или нет `corsheaders` в INSTALLED_APPS |
| OPTIONS в Network отсутствует/403 | `CorsMiddleware` стоит не выше `CommonMiddleware` |
| 401/403 уже на самом запросе | это не CORS — проверяй аутентификацию/права |
| запрос вообще не уходит | неверный URL backend или Django не запущен |

CORS не заменяет аутентификацию и проверку прав: он лишь разрешает браузеру
читать ответ с другого origin.
