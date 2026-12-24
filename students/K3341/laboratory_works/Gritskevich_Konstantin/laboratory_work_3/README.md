# ЛР3 · Лечебная клиника

Грицкевич Константин Олегович, K3341, вариант 10.

Сервер использует Django 5.2, DRF, Djoser и PostgreSQL. Django 5.2 поддерживает составные ключи графика и услуг. Для обновления уже созданной базы ЛР3 укажите прежние параметры подключения и выполните `python manage.py migrate`. Повторно создавать базу и загружать демонстрационные данные не нужно. Данные из старого прототипа SQLite автоматически не переносятся.

## PostgreSQL

Из каталога laboratory_work_3 в окружении с Python 3.11 и запущенным PostgreSQL выполните команды ниже. Укажите пользователя PostgreSQL с правами создания базы, установки btree_gist и создания тестовой базы. При необходимости задайте POSTGRES_PASSWORD и POSTGRES_PORT.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export POSTGRES_DB=clinic_lab3 POSTGRES_USER="$(whoami)" POSTGRES_HOST=127.0.0.1
createdb -h "$POSTGRES_HOST" -U "$POSTGRES_USER" "$POSTGRES_DB"
python manage.py migrate
python manage.py seed_clinic
python manage.py test
python manage.py runserver 127.0.0.1:8000
```

Команда createdb нужна один раз. В новом терминале снова активируйте окружение и экспортируйте переменные. По умолчанию используются база clinic_lab3, адрес 127.0.0.1 и порт 5432. Сервер не переключается на SQLite.

Команда seed_clinic предназначена для локальной демонстрации. Она создаёт пользователя admin с паролем admin123, если такой логин свободен. Для выдачи доступа откройте [пользователей Django](http://127.0.0.1:8000/admin/clinic_api/user/) и назначьте роль в разделе «Клиника».

[Описание API](docs/index.md) · [Клиент](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/tree/codex/lab4/students/K3341/laboratory_works/Gritskevich_Konstantin/laboratory_work_4)

[Отчёт на GitHub Pages](https://kostyamops.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr3/report/)
