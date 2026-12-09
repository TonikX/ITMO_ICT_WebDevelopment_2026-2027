# Практика 4.3. CORS

В сервере ЛР4 CorsMiddleware проверяет Origin при обращении к API. Разрешены только адреса из окружения. Проверка неавторизованного GET показывает, что заголовок CORS читается даже в ответе HTTP 401 с разрешённого источника.

Запустите frontend и backend ЛР4. Выполните `python3 practices/practice_4_3/verify_cors.py` из корня пакета. Затем откройте Network и сравните OPTIONS и POST при входе или выдаче. У разрешённых ответов есть `Access-Control-Allow-Origin` с адресом браузерного клиента.

[Задание](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab4/practice3/)
