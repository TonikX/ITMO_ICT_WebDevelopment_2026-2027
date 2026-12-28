# ЛР4. Альпинистский клуб

Воронцов Данил, К3340, ИСУ 489881. Вариант 15.

В папке находится самостоятельная копия сервера ЛР3 с настройками CORS и клиент на Vue 3, Vue Router и Vuetify.

## Запуск в PowerShell

Оба окна откройте в папке laboratory_work_4. Нужны Python 3.12 и Node.js 24 с npm.

В первом окне подготовьте учебную базу SQLite. При создании сотрудника задайте свои логин и пароль.

~~~powershell
python -m venv .venv
python init_local_env.py
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:LAB3_SQLITE = "1"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
~~~

При повторном запуске достаточно задать LAB3_SQLITE и выполнить runserver. Для PostgreSQL используйте [инструкцию ЛР3](LAB3.md) с отдельным именем проекта Docker и свободным портом базы. В этом режиме оставьте LAB3_SQLITE пустой.

Во втором окне соберите и запустите клиент.

~~~powershell
npm ci
npm run build
python -m http.server 15173 -b 127.0.0.1 -d dist
~~~

Откройте [клуб](http://127.0.0.1:15173/) или [практику 4.2](http://127.0.0.1:15173/#/practice). Остановить серверы можно сочетанием Ctrl+C.

Для разработки вместо http.server используйте Node.js 24 с npm, команды npm ci и npm run dev. Команда npm run build обновляет dist. Эта папка исключена из Git.

## Проверка

~~~powershell
$env:LAB3_SQLITE = "1"
.\.venv\Scripts\python.exe manage.py test mountaineering practice_3_2
.\.venv\Scripts\python.exe -m mkdocs serve -a 127.0.0.1:8001
~~~

[Отчёт ЛР4](docs/lab4.md) входит в общую документацию ЛР3 и ЛР4.
