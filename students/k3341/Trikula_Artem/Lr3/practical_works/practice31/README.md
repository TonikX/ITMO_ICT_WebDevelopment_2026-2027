# Практическая работа 3.1 — запросы Django ORM

## Цель

Освоить создание связанных записей, фильтрацию и агрегацию в Django ORM.

## Запуск

Выполните из корня репозитория в PowerShell. При запросе введите пароль пользователя `postgres`.

```powershell
psql -h 127.0.0.1 -p 5432 -U postgres -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE lr3_practice31;"
```

Настройте `Lr2/.env` по `Lr2/.env.example`. Следующие переменные задают подключение к учебной базе для текущего окна PowerShell. Введите пароль PostgreSQL, когда PowerShell его запросит.

```powershell
poetry install
$env:POSTGRES_HOST = '127.0.0.1'
$env:POSTGRES_PORT = '5432'
$env:POSTGRES_USER = 'postgres'
$env:POSTGRES_PASSWORD = Read-Host 'Пароль PostgreSQL' -MaskInput
$env:POSTGRES_PRACTICES_DB = 'lr3_practice31'
poetry run python Lr2/practical_works/manage.py migrate --noinput
poetry run python Lr2/practical_works/manage.py check
poetry run python Lr2/practical_works/manage.py migrate --check
poetry run python Lr2/practical_works/manage.py shell --pythonpath . --no-startup -c "from Lr3.practical_works.practice31.queries import run; run()"
Remove-Item Env:POSTGRES_HOST, Env:POSTGRES_PORT, Env:POSTGRES_USER, Env:POSTGRES_PASSWORD, Env:POSTGRES_PRACTICES_DB
```

## Запросы

Каждой задаче соответствует отдельный файл. Скрипт [queries.py](queries.py) запускает их по порядку.

1. [Создание объектов](task1_create_objects.py).
2. [Фильтрация](task2_filter_queries.py).
3. [Агрегация и аннотация](task3_aggregate_queries.py).

| Запрос | Пример Django ORM | Результат |
|---|---|---|
| A. Создание учебного набора | `seed()` | 7 владельцев, 6 машин, 7 удостоверений и 8 записей владения |
| B1. Марка Toyota | `car_rows.filter(brand="Toyota")` | Corolla и Camry |
| B2. Имя Олег | `owner_rows.filter(first_name="Олег")` | Олег Соколов и Олег Кузнецов |
| B3. Удостоверение по ID владельца | `licenses.get(owner_id=owners[1].pk)` | Экземпляр `DriverLicense` № 3100000001 |
| B4. Владельцы красных автомобилей | `owner_rows.filter(cars__color="красный").distinct()` | Анна Волкова, Павел Лебедев и Олег Соколов, каждый один раз |
| B5. Начало владения в 2010 году | `owner_rows.filter(ownerships__start_date__year=2010).distinct()` | Олег Соколов, одна строка |
| C1. Самая ранняя дата выдачи | `licenses.aggregate(earliest=Min("issued_on"))["earliest"]` | 2005-06-01 |
| C2. Самая поздняя дата начала владения Corolla | `ownerships.filter(car__model_name="Corolla").aggregate(latest=Max("start_date"))["latest"]` | 2021-01-01 |
| C3. Количество машин по водителям | `owner_rows.annotate(car_count=Count("cars", distinct=True)).order_by("username").values_list("username", "car_count")` | У Олега Соколова 2, у остальных по 1 |
| C4. Количество машин по маркам | `car_rows.values("brand").annotate(car_count=Count("pk")).order_by("brand")` | Ford 1, Kia 2, Lada 1, Toyota 2 |
| C5. Владельцы по дате выдачи | `owner_rows.annotate(first_issued_on=Min("licenses__issued_on")).order_by("first_issued_on", "pk").values_list("username", "first_issued_on").distinct()` | От Олега Соколова до Павла Лебедева, 7 строк, даты с 2005-06-01 по 2011-06-01 |
