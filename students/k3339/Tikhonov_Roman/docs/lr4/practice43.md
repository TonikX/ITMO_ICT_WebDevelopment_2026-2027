# Практика 4.3. Настройка CORS

Клиент на localhost:5173 и сервер на localhost:8000 - разные origin
(origin = схема + хост + порт). По умолчанию браузер запрещает скрипту
читать ответы чужого origin (same-origin policy); сервер разрешает чтение
заголовками CORS. Для POST с JSON браузер дополнительно отправляет
preflight-запрос OPTIONS с вопросом о разрешённых методах и заголовках.

## Изменения на сервере ЛР3

Установлен пакет django-cors-headers, в labor_exchange/settings.py:

- "corsheaders" добавлен в INSTALLED_APPS
- "corsheaders.middleware.CorsMiddleware" - первая строка MIDDLEWARE
  (чтобы preflight обрабатывался до CSRF и аутентификации)
- CORS_ALLOWED_ORIGINS = ["http://localhost:5173"]

Полный список разрешений CORS не открывался (CORS_ALLOW_ALL_ORIGINS не
используется): разрешён только конкретный origin клиента.

## Проверки

Preflight разрешённого origin:

    OPTIONS /api/professions/ Origin: http://localhost:5173
    -> 200, access-control-allow-origin: http://localhost:5173,
       access-control-allow-methods: DELETE, GET, OPTIONS, PATCH, POST, PUT,
       access-control-max-age: 86400

Preflight чужого origin: ответ 200 без access-control-заголовков - браузер
сам заблокирует чтение. Обычный GET без токена: 401, но заголовок
access-control-allow-origin присутствует - тело ошибки доходит до JS и
показывается в формах (иначе нельзя было бы показать причину отказа входа).
