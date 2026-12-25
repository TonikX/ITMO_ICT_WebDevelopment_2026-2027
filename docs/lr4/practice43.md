# Практическая работа 4.3

Vue работает на порту 5173, Django — на 8004. Разные порты означают разные origin.
Для разрешения обращения к серверу в отдельном профиле config/lab4_settings.py
подключён django-cors-headers.

```python
INSTALLED_APPS = [*INSTALLED_APPS, 'corsheaders']
MIDDLEWARE = ['corsheaders.middleware.CorsMiddleware', *MIDDLEWARE]
CORS_ALLOWED_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
]
CORS_URLS_REGEX = r'^/(api|auth)/'
```

Настройки наследуют существующий settings.py: модели, PostgreSQL, DRF,
Djoser и схема токенной авторизации остаются прежними. CorsMiddleware расположен до
CommonMiddleware. Не включается разрешение для произвольных источников.

Для проверки при работающем сервере:

```bash
curl -i http://127.0.0.1:8004/api/games/ \
  -H 'Origin: http://localhost:5173'
curl -i -X OPTIONS http://127.0.0.1:8004/api/library/ \
  -H 'Origin: http://localhost:5173' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type,authorization'
```

Ожидается Access-Control-Allow-Origin: http://localhost:5173.
Preflight разрешает content-type и authorization. CORS не заменяет проверку
токена: запрос к /api/library/ без авторизации возвращает 401.

Тест на копии сервера ЛР3 с настоящей PostgreSQL: разрешённые origins
получили заголовок, посторонний origin — нет. Все 9 тестов прежнего API прошли.

[Вывод проверки](cors-results.txt).
