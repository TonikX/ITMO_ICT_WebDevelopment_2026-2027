# ЛР3 · Администратор гостиницы

К3339 · Влад Глухов · вариант 1

[Отчёт](https://monak23.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr3/report/) · [Описание API](https://monak23.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr3/api/) · [Клиент ЛР4](https://github.com/monak23/ITMO_ICT_WebDevelopment_2026-2027/tree/k3339-lab4/students/k3339/laboratory_works/Glukhov_Vlad/laboratory_work_4)

## Windows 10 и 11

Основной вариант использует PostgreSQL 16. Нужны Python 3.12 x64 с Python Launcher, запущенный Docker Desktop с Linux-контейнерами и доступ к сети при первом запуске. При установке Python включите Add Python to PATH.

1. Распакуйте ZIP и скопируйте папку `laboratory_work_3` в короткий путь, например `C:\web\laboratory_work_3`. Запускайте файлы из распакованного каталога.
2. Запустите `start.cmd`. Скрипт создаёт .venv, запускает контейнер БД на 127.0.0.1:55432, устанавливает зависимости и применяет миграции. При пустом номерном фонде он добавляет учебные данные. Первый запуск занимает больше времени из-за установки пакетов.
3. В этом окне появятся случайный логин и пароль администратора. Дождитесь сообщения о запуске Django и оставьте окно открытым. При следующем запуске создаётся новая учётная запись.
4. Откройте [API](http://127.0.0.1:8001/api/). Войдите через Log in в правом верхнем углу или запустите клиент из ЛР4 с теми же данными. Регистрация через клиент даёт обычные права.
5. Для остановки API нажмите Ctrl+C. Для остановки контейнера выполните `docker compose down` из папки лабораторной. Том с данными сохраняется.

Для проверки без Docker запустите `start-sqlite.cmd` **вместо** `start.cmd`. Это отдельная локальная база SQLite без блокировок строк PostgreSQL. В каждом режиме свои данные и пользователи. Одновременно запускать оба режима нельзя.

## Ручной запуск и проверка

Из каталога работы в активированном окружении Python 3.12 выполните следующие команды.

```sh
docker compose up -d --wait
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py demo_login
python manage.py test
python manage.py runserver 127.0.0.1:8001
```

Собственная PostgreSQL настраивается через PGHOST, PGPORT, PGDATABASE, PGUSER и PGPASSWORD. Создайте схему hotel_reception и задайте права на создание таблиц. На собственной базе вместо demo_login используйте `python manage.py seed_demo` и `python manage.py createsuperuser`. Для тестов нужно право создавать отдельную БД. Настройки DEBUG и параметры локального Compose предназначены только для разработки.

Для практики 3.1 выполните `python practice_3_1/manage.py migrate` и `python practice_3_1/manage.py practice_orm`. Практика 3.2 доступна администратору по маршрутам `/api/practice/warriors/`, `/api/practice/skills/` и `/api/practice/professions/`.

Для сборки отчёта выполните `python -m pip install -r requirements-docs.txt` и `mkdocs build --strict` из каталога работы.
