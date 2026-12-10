# ЛР4. Интерфейс администратора гостиницы

Прель Александр · К3441 · вариант 1. Интерфейс на Vue 3 использует API гостиницы из ЛР3. [Отчёт MkDocs и снимки экранов](https://alexander-prel.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr4/index.html).

## Запуск

Запустите [API ЛР3 по инструкции](https://github.com/Alexander-Prel/ITMO_ICT_WebDevelopment_2026-2027/tree/k3441-prel-lr3/students/K3441/laboratory_works/Prel_Alexander/laboratory_work_3) в отдельной рабочей копии. Оставьте сервер на http://127.0.0.1:9030/api/ запущенным. Во втором терминале из корня ветки ЛР4 выполните команды для Node.js 22.12+ или 24.

~~~bash
cd students/K3441/laboratory_works/Prel_Alexander/laboratory_work_4
npm ci
npm run dev
~~~

Откройте http://127.0.0.1:5173 и войдите в учебную учётную запись admin / DemoAdmin!2026. Для проверки обычной роли используйте student / DemoStudent!2026. Команда npm run build собирает статические файлы в dist.

Для локальной сборки отчёта установите MkDocs 1.6.1 и выполните в папке работы команду `python3 -m mkdocs build --strict`.
