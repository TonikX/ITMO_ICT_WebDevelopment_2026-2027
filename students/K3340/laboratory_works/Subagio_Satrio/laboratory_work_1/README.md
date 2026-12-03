# ЛР1. Работа с сокетами — исходный код

**Студент:** Субагио Сатрио
**Группа:** K3340
**Вариант:** 4 — площадь параллелограмма

---

## Документация

Полный отчёт по работе (описание протоколов, листинги кода, примеры работы
в терминале, скриншоты) опубликован на сайте документации:

- локально: <http://127.0.0.1:8000/lr1/report/> (после `py -m mkdocs serve` из корня репозитория)
- онлайн: <https://TioSatrio100.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr1/report/>

Исходный файл отчёта — [`docs/lr1/report.md`](../../../../../docs/lr1/report.md).

---

## Состав папки

| Папка | Содержимое |
|-------|------------|
| `task1_udp/` | UDP сервер и клиент — обмен «Hello, server» / «Hello, client» |
| `task2_tcp_calc/` | TCP сервер и клиент — площадь параллелограмма (вариант 4) |
| `task3_http_page/` | HTTP сервер + `index.html` — раздача страницы по HTTP |
| `task4_chat/` | Многопользовательский чат на `threading` |
| `task5_web_server/` | Веб-сервер журнала оценок (GET/POST) |

---

## Быстрый запуск

Команды выполняются из корня репозитория. Подробные инструкции с ожидаемым
выводом — в `docs/lr1/report.md`, раздел **«Как запустить»**.

```powershell
# Задание 1 — UDP
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task1_udp\server.py
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task1_udp\client.py

# Задание 2 — TCP калькулятор
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task2_tcp_calc\server.py
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task2_tcp_calc\client.py

# Задание 3 — HTTP страница (открыть http://localhost:8080)
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task3_http_page\server.py

# Задание 4 — чат (сервер + 2..N клиентов в отдельных терминалах)
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task4_chat\server.py
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task4_chat\client.py

# Задание 5 — журнал оценок (открыть http://localhost:8080)
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task5_web_server\server.py
```

!!! warning "Порт 8080"
    Задания 2, 3, 4 и 5 используют один и тот же TCP-порт 8080 —
    запускайте их **по одному**. Если порт занят, появится
    `OSError: [WinError 10048]`.

---

## Зависимости

Внешних зависимостей нет — только стандартная библиотека Python:
`socket`, `threading`, `pathlib`, `urllib.parse`.
