# ЛР3. REST API библиотеки

Илья Востров, K3339. Вариант 2.

## Запуск

Включите Docker Desktop. Из каталога laboratory_work_3 выполните

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
docker compose up -d --wait
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver 8000
```

Создание окружения и суперпользователя достаточно выполнить один раз.

- [Swagger UI](http://127.0.0.1:8000/api/swagger/)
- [REST API](http://127.0.0.1:8000/api/v1/)
- [Django Admin](http://127.0.0.1:8000/admin/)
- [Методы и примеры запросов](docs/index.md)

Без входа доступно чтение каталога. Для работы с читателями и выдачами войдите как сотрудник через Django Admin или получите токен через POST /api/v1/token/login/.

Проверка — `python manage.py test library`. Документация — `mkdocs serve -a 127.0.0.1:8001`.
