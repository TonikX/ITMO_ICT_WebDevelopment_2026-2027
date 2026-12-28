# АПЕКС · Табло автогонок

ЛР2, вариант 6. Котков Дмитрий Александрович, K3340.

Проект рассчитан на локальную демонстрацию. Django 3.2.25 работает с PostgreSQL 16 через ORM. Интерфейс табло использует Jinja2, административная панель — шаблоны Django.

## Запуск в Docker Desktop

Выполняйте команды в каталоге `students/K3340/Kotkov_Dima/laboratory_work_2`. При первой установке скопируйте `.env.example` в `.env` и заполните `PGPASSWORD` случайным паролем. На Mac это можно сделать одной командой, которая сохранит существующий файл.

```bash
test -f .env || (umask 077 && sed "s/^PGPASSWORD=$/PGPASSWORD=$(openssl rand -hex 24)/" .env.example > .env)
```

Запустите проект. Сервис `web` дождётся готовности базы и применит миграции.

```bash
docker compose up -d --build
docker compose logs -f web
```

Когда в журнале появится `Starting development server`, нажмите Ctrl+C для выхода из просмотра журнала. В новой базе один раз выполните следующие команды.

```bash
docker compose exec web python manage.py demo
docker compose exec web python manage.py createsuperuser
```

Откройте [календарь](http://127.0.0.1:8000/). Команда demo создаёт десять этапов, трёх гонщиков и протоколы двух гонок. У учебных пилотов вход отключён. Для участия зарегистрируйте свой аккаунт. Для работы судьи войдите под созданным суперпользователем.

Для остановки используйте `docker compose stop`, для повторного запуска — `docker compose up -d`. База остаётся в томе `pgdata`. Флаг `-v` у команды `docker compose down` удаляет том вместе с данными. PostgreSQL использует пароль из `.env` при создании базы. Изменение файла само по себе не меняет пароль в существующей базе.

## Запуск Django из PyCharm на Mac

Достаточно запустить `docker compose up -d db`. В `.env` укажите `PGHOST=127.0.0.1` и `PGPORT=5432`. Если порт занят, выберите свободный в `PGPORT` и повторите запуск базы. Внутри Docker сервис `web` обращается к `db:5432`. Оба режима используют одни и те же гонки и аккаунты.

При первой установке без готового окружения выполните в каталоге ЛР2 следующие команды. В Windows для активации в Git Bash используйте `source .venv/Scripts/activate`.

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
```

Для пустой базы выполните `python manage.py demo` и `python manage.py createsuperuser`. При работе с уже заполненной базой этот шаг можно пропустить.

В PyCharm откройте `Kotkov_Dima`, в **Run → Edit Configurations** выберите конфигурацию Python. Укажите пути относительно папки проекта.

| Поле | Значение |
| --- | --- |
| Python interpreter | `laboratory_work_2/.venv/bin/python` |
| Script path | `laboratory_work_2/manage.py` |
| Parameters | `runserver 127.0.0.1:8003` |
| Working directory | `laboratory_work_2` |

Нажмите Run или Debug и откройте [табло на порту 8003](http://127.0.0.1:8003/). Для запуска из терминала используйте `.venv/bin/python manage.py runserver 127.0.0.1:8003`. Порт 8000 остаётся за Docker. Файл `.env` загружается из каталога ЛР2 автоматически. При работе без Docker можно использовать уже созданную базу PostgreSQL, указав её параметры в `.env`.

## Что показать

1. В календаре выберите открытые этапы. Перейдите на вторую страницу и проверьте фильтр.
2. Создайте аккаунт, заполните заявку и измените её в разделе «Мои заявки». Удалите заявку и подайте снова.
3. Оставьте комментарий с оценкой и откройте гонку в другом браузере под администратором.
4. В карточке участника выберите «Внести результат». Введите номер заезда, время в секундах и место. Проверьте таблицу и [Django Admin](http://127.0.0.1:8000/admin/racing/result/).
5. Из каталога ЛР2 запустите `docker compose exec web python manage.py test` или `.venv/bin/python manage.py test`. Для этого у пользователя PostgreSQL должно быть право создать временную тестовую базу.

Отчёт находится в `docs/lr2/report.md` от корня репозитория. Для просмотра используйте отдельное окружение в корне. При первой установке выполните `python3 -m venv .venv` и `.venv/bin/python -m pip install -r requirements-docs.txt`, затем `.venv/bin/python -m mkdocs serve -a 127.0.0.1:8001`. Откройте [отчёт ЛР2](http://127.0.0.1:8001/lr2/report/).
