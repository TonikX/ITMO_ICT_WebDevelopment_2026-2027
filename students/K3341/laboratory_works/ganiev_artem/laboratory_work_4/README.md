# ЛР4. Vue-клиент бронирования аудиторий

Клиент на Vue 3, Vite и Vuetify 4. Реализованный набор интерфейсов подготовлен к согласованию с преподавателем. Данные загружаются из [ЛР3](https://github.com/Flooderio/ITMO_ICT_WebDevelopment_2026-2027/blob/507f532e564780852df97d36d745662ed79117c4/students/K3341/laboratory_works/ganiev_artem/laboratory_work_3/README.md), которая использует модели [ЛР2](https://github.com/Flooderio/ITMO_ICT_WebDevelopment_2026-2027/blob/507f532e564780852df97d36d745662ed79117c4/students/K3341/laboratory_works/ganiev_artem/laboratory_work_2/README.md). Для проверки CORS браузер обращается к Django напрямую через другой локальный порт.

## Запуск

[Ветка с ЛР2–4 для совместного запуска](https://github.com/Flooderio/ITMO_ICT_WebDevelopment_2026-2027/tree/507f532e564780852df97d36d745662ed79117c4).

1. Запустите ЛР3 на `127.0.0.1:8000` с PostgreSQL, наполните каталог через `seed_rooms` и создайте администратора через `createsuperuser`.
2. Из этой папки выполните:

```powershell
Set-Location frontend
npm.cmd ci --ignore-scripts
npm.cmd run dev
```

Откройте `http://127.0.0.1:5175/`. Для запуска собранной версии используйте `npm.cmd run build`. По умолчанию клиент обращается к `http://127.0.0.1:8000/api/`. Переменная установки `VITE_API_BASE_URL` меняет origin API при сборке. Токен находится в памяти вкладки. После обновления страницы войдите снова.

## Проверка

Из `frontend` выполните `npm.cmd run practice` для практики JavaScript. Из папки ЛР4 соберите отчёт командой `python -m mkdocs build --strict` в окружении с MkDocs.

Для сквозного сценария соберите Vue, установите Playwright в локальное окружение проверки или задайте `BOOKING_PLAYWRIGHT_MODULE` путём к установленному модулю. Из `laboratory_work_3` выполните `pwsh -NoProfile -File ./verify-postgres.ps1 -Browser`. Сценарий использует Edge в headless-режиме, синтетические учётные записи, временную базу и локальные порты 8000 и 5175. При необходимости `BOOKING_BROWSER_CHANNEL` задаёт другой установленный Chromium-канал.

[Отчёт MkDocs](docs/index.md)
