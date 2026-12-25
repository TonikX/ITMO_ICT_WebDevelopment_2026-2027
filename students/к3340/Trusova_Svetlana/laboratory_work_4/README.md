# Лабораторная работа № 4 · Учебная часть колледжа

Светлана Трусова · К3340 · Вариант 12

В каталоге backend находится адаптированная копия Django API из laboratory_work_3/college. Исходная ЛР3 остаётся независимой. Для работы в отдельном окружении с Python 3.13 используется Django 5.2, DRF 3.16, Djoser и django-cors-headers. Клиент — Vue 3, Vite, Vue Router, Axios и Vuetify. В папке docs находятся исходники отчёта MkDocs.

## Быстрый запуск в Windows

1. Распакуйте весь каталог laboratory_work_4. Запускайте файлы из распакованной папки. Нужны Python 3.13 с py, Node.js 22.14 или 24 LTS и интернет для установки зависимостей. Освободите порты 8000 и 5173.
2. Запустите start.cmd. Установятся зависимости, создадутся локальная база и демонстрационные записи. При первом запуске сохраните пароли для dean_demo и dispatcher_demo из терминала. Нажмите любую клавишу и оставьте оба окна открытыми.
3. Откройте http://127.0.0.1:5173/ и войдите как dean_demo. Вторую роль удобнее показывать в отдельном приватном окне. При регистрации с сайта новая запись не получает служебных прав.
4. Для практики 4.2 запустите дополнительно practice.cmd. Откройте http://127.0.0.1:5173/hi и перейдите к каталогу. Его API использует порт 8001 и отдельную базу. Практика 4.1 доступна по адресу http://127.0.0.1:5173/practice1/index.html.
5. Для остановки используйте Ctrl+C в терминалах серверов.

[Ручной запуск и сценарий демонстрации](docs/demo.md) · [Интерфейсы](docs/interfaces.md) · [API](docs/api.md) · [Практики](docs/practice.md)

## Доступ и базы данных

При повторном запуске демопароли не печатаются. Чтобы задать новый пароль, откройте PowerShell в папке работы и выполните:

```powershell
.\.venv\Scripts\python.exe backend/manage.py changepassword dean_demo
```

Команда set_role назначает одну из ролей dean, dispatcher или none. Замените my_login логином зарегистрированного пользователя.

```powershell
.\.venv\Scripts\python.exe backend/manage.py set_role my_login dispatcher
```

Для локальной демонстрации используется SQLite. Для PostgreSQL запустите сервер вручную, задав USE_SQLITE=0, PGDATABASE, PGUSER, PGPASSWORD, PGHOST и PGPORT в окружении. Используйте отдельную пустую базу college_lr4. Выполните migrate и один раз demo, затем зарегистрируйте сотрудников и назначьте роли. Команда lab_demo предназначена только для локальной SQLite. Не запускайте start.cmd для подключения к PostgreSQL.

## Самостоятельная проверка

В PowerShell из папки работы после установки зависимостей:

```powershell
npm.cmd run build
.\.venv\Scripts\python.exe backend/manage.py test core
.\.venv\Scripts\python.exe backend/manage.py test warriors --settings=practice_settings
.\.venv\Scripts\python.exe -m mkdocs build --strict
.\.venv\Scripts\python.exe -m mkdocs serve -a 127.0.0.1:8002
```

После последней команды локальный отчёт доступен на http://127.0.0.1:8002/. Для остановки нажмите Ctrl+C.

## Скриншоты

В отчёте используются восемь скриншотов в формате WebP. Они хранятся в [docs/images](docs/images/) и подключены напрямую в [описании интерфейсов](docs/interfaces.md) и [практических работах](docs/practice.md).

| Файл | Что показано |
| --- | --- |
| [students.webp](docs/images/students.webp) | Состав группы ИС-11 после добавления студентки |
| [schedule.webp](docs/images/schedule.webp) | Расписание группы ИС-11 |
| [conflict.webp](docs/images/conflict.webp) | Предупреждение о занятости преподавателя и кабинета |
| [counts.webp](docs/images/counts.webp) | Численность студентов по курсам |
| [statement.webp](docs/images/statement.webp) | Сводная ведомость группы ИС-11 |
| [excel.webp](docs/images/excel.webp) | Ведомость после выгрузки в Excel |
| [warriors.webp](docs/images/warriors.webp) | Новая запись в каталоге воинов |
| [cors.webp](docs/images/cors.webp) | Заголовки CORS в ответе на POST-запрос со статусом 201 |

Чтобы обновить скриншот, замените файл, сохранив его имя и формат, и пересоберите отчёт. Если имя изменилось, обновите ссылку в соответствующем Markdown-файле и в таблице выше. Перед публикацией убедитесь, что на снимках нет паролей, токенов, cookies и персональных данных.

## Единый сайт ЛР1–4

Для локальной структуры форка поместите laboratory_work_4 рядом с laboratory_work_3 в students/к3340/Trusova_Svetlana. В корне форка должен быть сохранён прежний каталог site с lr1/report/index.html, lr2/report/index.html и изображениями. Для первых двух работ скрипт использует содержимое статей собранного сайта, поскольку их исходников Markdown в личном каталоге нет. Для третьей и четвёртой работ используются исходники Markdown. Сборка создаёт отдельную папку combined-site, исходный site не меняется. Не храните в combined-site ручные правки.

```powershell
.\.venv\Scripts\python.exe combined.py
.\.venv\Scripts\python.exe -m http.server 8003 --bind 127.0.0.1 --directory combined-site
```

Откройте http://127.0.0.1:8003/ и проверьте переходы между всеми отчётами. Публикация выполняется отдельно. Отдельная публикация только локального site ЛР4 на место общего сайта потеряет ссылки на старые работы.

## Перед сдачей

Сохраните package-lock.json, который создаётся при первом npm install. В состав исходников входят src, public, backend, docs, конфигурации, скрипты, README.md, .gitignore и файлы зависимостей. Не добавляйте виртуальное окружение, node_modules, базы, пароли, dist, site и combined-site в ветку исходников.
