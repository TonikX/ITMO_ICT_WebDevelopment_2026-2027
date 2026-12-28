# Практика 3.2. Воины

Бандурин Егор Сергеевич, K3339.

REST API для работы с воинами, профессиями и навыками. Команда `seed_demo` заполняет пустую базу SQLite.

```bash
cd students/K3339/practical_works/Bandurin_Egor/simple_drf_project/practice_3_2
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8002
```

[Список воинов](http://127.0.0.1:8002/war/warriors/) доступен после запуска сервера. Для проверки выполните `python manage.py test`.

[Методы API и примеры JSON](../../../../../../docs/practices/practice-32.md)
