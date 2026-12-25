# ЛР4. Клиент бильярдного клуба

Реализованы [11 согласованных экранов](docs/interfaces.md) на Vue 3, Vue Router, Vuetify и Vite. [Отчёт](docs/index.md) · [Снимки экранов](docs/screens.md) · [Практики](docs/materials.md).

## Локальный запуск

Из корня laboratory_work_4 запустите в первом терминале сервер **этой ветки** по [инструкции ЛР3](../laboratory_work_3/README.md), включая установку зависимостей, миграции и seed_demo. Нужен PostgreSQL. В другом терминале выполните

```sh
cd frontend
npm ci
npm test
npm run build
npm run dev
```

Откройте http://127.0.0.1:5173/tables. Для входа администратора используйте созданную при настройке учётную запись. Если API слушает другой порт, запустите, например, `API_TARGET=http://127.0.0.1:8014 npm run dev`. Практика 4.2 запускается отдельно и требует собственного учебного сервера.

## Документация

Установите пакеты из requirements-docs.txt в виртуальное окружение. В папке работы выполните `mkdocs build --strict`. Для общего отчёта из корня репозитория запустите

```sh
python students/K3340/laboratory_works/Borisuk_Evgeniy/laboratory_work_3/scripts/build_report.py
mkdocs build --strict
```
