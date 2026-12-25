# ЛР4. Завуч школы

К3340, Афанасьев Дмитрий. Вариант 3.

Клиент использует Django-проект ЛР3. Нужны Node.js 22.12+ или 24, npm, Python 3.12–3.14 и PostgreSQL. Команды выполняются из laboratory_work_4.

## Сервер

В LAB3 укажите каталог с manage.py из ветки lab3. Если работы лежат рядом, подойдёт путь ниже. Создайте пустую базу school4 под своей ролью PostgreSQL. Для подключения используются PGHOST, PGPORT, PGUSER и PGPASSWORD.

```sh
export LAB3="$(cd ../laboratory_work_3 && pwd)"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r "$LAB3/requirements.txt" -r backend/requirements.txt
export PYTHONPATH="$LAB3:$PWD/backend"
export DJANGO_SETTINGS_MODULE=settings4
export PGDATABASE=school4
createdb school4
python -m django migrate
python -m django createsuperuser
python -m django shell -c 'from seed4 import populate; populate()'
python -m django runserver 127.0.0.1:8300
```

Для повторного старта нужны переменные окружения, активация .venv и runserver. Демонстрационные данные рассчитаны на пустую базу. Для существующей базы пропустите её создание и заполнение.

## Клиент

В другом терминале выполните `npm ci` и `npm run dev`. Откройте [расписание](http://127.0.0.1:5173/schedule) под созданным суперпользователем. При регистрации через сайт доступен только профиль. Права завуча определяет is_staff на сервере.

Адрес API по умолчанию http://127.0.0.1:8300. Для другого адреса задайте VITE_API_URL без завершающего слеша. Сборка клиента выполняется командой `npm run build`. Для просмотра отчёта выполните `mkdocs serve -a 127.0.0.1:8301` в окружении Python.
