# Web-программирование · практики 2.1–2.3 и 3.1–3.2

Проект на Django содержит реестр автовладельцев и отдельное приложение DRF с учебными персонажами. Все записи, номера, адреса и пользователи для проверки вымышлены. Личный номер варианта Web требует сверки с журналом потока.

## Запуск практик

В PowerShell из каталога `simple_django_web_project`, с Python 3.12:

```powershell
py -3.12 -m venv .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
$python = '.venv/Scripts/python.exe'
& $python manage.py migrate
& $python manage.py practice31
& $python manage.py seed_warriors
& $python manage.py createsuperuser
& $python manage.py runserver 127.0.0.1:8000 --noreload --insecure
```

В уже подготовленном окружении родительской папки вместо создания `.venv` можно задать `$python = '../.venv/Scripts/python.exe'`. При отсутствии uv используйте `& $python -m pip install -r requirements.txt` для окружения, созданного через `py -m venv`. Создайте локального администратора с новым паролем. Синтетические владельцы из `practice31` имеют отключённый вход.

| Путь | Назначение |
|---|---|
| `/` | Каталог машин из учебной базы |
| `/admin/` | Войти администратором. Найти модели владельцев, автомобилей, периодов владения и удостоверений |
| `/owners/` | Список и создание владельца. Для входа используйте администратора |
| `/owners/<id>/` | ФИО, дата рождения и история владения по ID |
| `/cars/<id>/` | Карточка машины. У администратора есть редактирование и удаление |
| `/api/warriors/` | Список персонажей, вложенные профессии и навыки. Создание доступно сотруднику |
| `/api/warriors/skills/` | Список навыков и создание навыка сотрудником |

`practice31` создаёт 7 владельцев, 6 машин, 7 удостоверений, 12 периодов и печатает JSON с ORM-выборками. `seed_warriors` выводит ссылку на карточку персонажа. У проекта `DEBUG=False`. Флаг `--insecure` обслуживает локальные стили Django Admin на loopback. Ключ Django генерируется при старте, поэтому после перезапуска нужно снова войти.

## Проверка и отчёт

```powershell
& $python manage.py check
& $python manage.py makemigrations --check --dry-run
& $python manage.py test --verbosity 2
uv pip install --python $python -r requirements-docs.txt
& $python -m mkdocs build --strict
```

[Отчёт](docs/index.md) · [Описание API](docs/api.md)
