# Практика 4.3 — CORS

Клиент практики 4.2 и его API — разные источники: `http://127.0.0.1:5175` и `http://127.0.0.1:8001`.

Настройки в `practice/practice_4_2/backend/django_project_fedorova/settings.py`:

- `corsheaders` в `INSTALLED_APPS`;
- `CorsMiddleware` выше `CommonMiddleware`;
- `CORS_ALLOWED_ORIGINS` для `localhost:5175` и `127.0.0.1:5175`.

`CORS_ALLOW_ALL_ORIGINS` не включён.

Для клиники то же самое в `backend/config/settings.py`: origin Vite `5173` и `5174`.

Проверка: открыть страницу воинов и посмотреть ответ. В нём должен быть `Access-Control-Allow-Origin`. JSON `POST /api/warriors/` сначала отправляет `OPTIONS`, если разрешение ещё не закэшировано.
