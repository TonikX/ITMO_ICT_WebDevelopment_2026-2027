# Практика 4.3 · CORS

Настройка выполнена в `laboratory_work_4/backend/library_project/settings.py`: приложение corsheaders, middleware выше CommonMiddleware, ограниченные origins из окружения и только API-маршруты.

После запуска ЛР4 выполните:

```bash
python3 verify_cors.py --api http://127.0.0.1:8000 --origin http://localhost:5173
```

Скрипт проверяет OPTIONS и чтение ответа с разрешённого origin, отказ для постороннего origin и требование токена даже при разрешённом CORS. В браузере откройте Network и сравните OPTIONS и POST при входе или выдаче.
