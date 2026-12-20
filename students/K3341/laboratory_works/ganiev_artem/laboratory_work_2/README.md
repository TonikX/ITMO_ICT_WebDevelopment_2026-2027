# ЛР2. Бронирование учебных аудиторий

Локальный проект на Django, PostgreSQL и Jinja2. «Бронирование учебных аудиторий» выбрано как предложение индивидуального варианта. Тема и функционал ждут согласования с преподавателем. Использован Django 5.2 LTS, как в локальных практиках, при указанной в методичке версии Django 3.

## Запуск

Из этой папки, с Python 3.12 и доступной локальной PostgreSQL, задайте имя уже созданной базы и логин её владельца. Подставьте свои значения и локальный порт.

```powershell
uv venv --python 3.12 .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
$env:BOOKING_DB_NAME = 'campus_booking'
$env:BOOKING_DB_USER = 'campus_role'
$env:BOOKING_DB_PORT = '5432'
$env:BOOKING_DB_PASSWORD = Read-Host 'Пароль локальной роли PostgreSQL' -MaskInput
$python = './.venv/Scripts/python.exe'
& $python manage.py migrate
& $python manage.py seed_rooms
& $python manage.py createsuperuser
& $python manage.py runserver 127.0.0.1:8000 --insecure
```

Откройте `http://127.0.0.1:8000/`. Синтетические корпуса, аудитории и оснащение создаёт `seed_rooms`. Регистрация в интерфейсе создаёт обычную учётную запись. Администратор входит через `/accounts/login/` или `/admin/` с паролем, заданным при `createsuperuser`. `--insecure` нужен локальному `runserver` для раздачи CSS при `DEBUG=False`. Для повторного входа после перезапуска обычно потребуется заново ввести пароль. Можно задать постоянный локальный `BOOKING_SECRET_KEY` через окружение.

## Проверка и отчёт

```powershell
& $python manage.py test rooms
& $python -m mkdocs build --strict
```

Для тестов роль PostgreSQL должна иметь право создать отдельную тестовую базу. В корневой папке Web есть [сценарий временной PostgreSQL с тестами ЛР2–3](https://github.com/Flooderio/ITMO_ICT_WebDevelopment_2026-2027/blob/507f532e564780852df97d36d745662ed79117c4/students/K3341/laboratory_works/ganiev_artem/laboratory_work_3/verify-postgres.ps1). По `BOOKING_SQLITE=1` можно отдельно запустить быстрый тест интерфейса без PostgreSQL. Проверка одновременной записи запускается на PostgreSQL.

[Отчёт MkDocs](docs/index.md) · [Практики 2.1–2.3](https://github.com/Flooderio/ITMO_ICT_WebDevelopment_2026-2027/blob/itmo/ganiev-practices-pr/students/K3341/practical_works/ganiev_artem/simple_django_web_project/README.md)
