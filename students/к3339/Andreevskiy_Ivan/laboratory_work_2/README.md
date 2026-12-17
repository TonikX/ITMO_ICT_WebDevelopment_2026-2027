# Лабораторная работа №2 — Список отелей

Андреевский Иван, К3339, поток 1.3. Вариант 1.

Django 3.2, PostgreSQL 16, Jinja2. Практики 2.1–2.3 находятся в отдельном проекте `../practical_works/simple_django_web_project`.

## Запуск

Требуются Python 3.9–3.10, Docker с Compose. Команды выполняются из корня проекта.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

В `.env` задайте собственные `DJANGO_SECRET_KEY` и `DB_PASSWORD`. Локальный `.env` на компьютере автора уже настроен; заменять его командой `cp` при повторном запуске не нужно.

```bash
docker compose up -d --wait db
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Сайт: <http://127.0.0.1:8000/>. Админка: <http://127.0.0.1:8000/admin/>.
Логины и случайные пароли учебного администратора и гостя создаются командой `seed_demo` в `.local/demo_credentials.txt`.
Для собственного администратора: `python manage.py createsuperuser`.

PostgreSQL доступен только локально на порту 55432. Для своего сервера измените `DB_*` в `.env`; SQLite в настройках основного проекта не используется.

## Локальный PostgreSQL без Docker

На компьютере автора проверен отдельный PostgreSQL 16 из Homebrew. Запустить тот же локальный кластер можно командой:

```bash
python scripts/start_local_postgres.py
```

Скрипт использует `.env`, создаёт кластер в `.local/postgres` и базу при первом запуске. При необходимости задайте `PG_BIN` — каталог с `initdb` и `pg_ctl`. После запуска выполните миграции и `seed_demo`, как выше. Docker и локальный сервер являются двумя способами запуска одной PostgreSQL-базы; одновременно занимать один порт они не должны.

## Возможности

Регистрация и вход; поиск отелей и фильтры по цене и вместимости; пагинация; создание, редактирование и отмена своих бронирований; отзывы с оценкой 1–10. Сотрудники видят отчёт постояльцев и страницу заселения/выселения. Для изменения проживания требуется разрешение `hotels.change_booking`; суперпользователь имеет его по умолчанию.

В Django Admin выберите бронирование и действие «Заселить выбранных гостей» или «Выселить выбранных гостей». Заселение возможно в период бронирования, после выселения предыдущего гостя. Фактические даты записываются автоматически. Обычный пользователь меняет и отменяет только брони до заселения.

Отчёт охватывает период от начала дня с той же датой предыдущего календарного месяца до текущего момента, включая пересекающие границу проживания. Например, 9 декабря — с 9 ноября. Если такой даты нет, используется последний день предыдущего месяца. Незаселённые бронирования в отчёт не входят.

## Проверка и документация

```bash
python manage.py test hotels
python manage.py check
python manage.py makemigrations --check --dry-run
mkdocs build --strict
mkdocs serve -a 127.0.0.1:8002
```

Отчёт MkDocs: `docs/`, конфигурация `mkdocs.yml`.

Практики:

```bash
cd ../practical_works/simple_django_web_project
python manage.py migrate
python manage.py seed_practices
python manage.py test
python manage.py runserver 8001
cd ../../laboratory_work_2
```

Учётные данные практик: `../practical_works/simple_django_web_project/demo_credentials.txt`. Практики используют отдельную SQLite-базу согласно учебному гайду. Пользователь `CarOwner(AbstractUser)` содержит дополнительные поля и задан с первой миграции.

## Сдача

```bash
python scripts/build_submission.py
```

Готовый ZIP: `dist/andreevskiy_ivan_K3339_lab2.zip`. Внутри — `students/к3339/Andreevskiy_Ivan/laboratory_work_2/` и `students/к3339/Andreevskiy_Ivan/practical_works/simple_django_web_project/`. Архив не содержит паролей, баз данных и виртуального окружения; данные воспроизводятся командами миграции и заполнения.

Первоначальная база отелей сохранена локально в `.local/db.before-lab-completion.sqlite3`, экспорт — `.local/sqlite-data.json`. При переносе на PostgreSQL импортирована копия существующих записей; в демонстрационные даты заселения они автоматически не превращались.

Условия: <https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab2/assignment/>.
