# 4.3. CORS

В laboratory_work_3/config/settings.py подключён corsheaders. CorsMiddleware стоит перед CommonMiddleware. Для /api/v1/ разрешены http://localhost:5173 и http://127.0.0.1:5173.

Запустите сервер ЛР3 на 8000 и выполните `python3 check.py` из этой папки. При другом порте задайте переменную VITE_API_URL с полным базовым путём, включая /api/v1/.

| Проверка | Ожидаемый результат |
|---|---|
| GET books/ | 200 и адрес клиента в Access-Control-Allow-Origin |
| OPTIONS token/login/ | 200, разрешены POST, Content-Type и Authorization |
| POST token/login/ с пустым JSON | 400 из-за отсутствующих данных, заголовок CORS присутствует |
| Запросы от https://example.org | Заголовок Access-Control-Allow-Origin отсутствует |

В браузере откройте Network и войдите в систему. При первом входе до кэширования разрешения виден OPTIONS, затем POST token/login/ и GET users/me/. Успешный вход возвращает 200.
