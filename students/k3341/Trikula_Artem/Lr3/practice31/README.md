# Практика 3.1 — запросы Django ORM

Скрипт использует модели и миграции из `Lr2/practical_works`. Создайте пустую учебную PostgreSQL-базу `lr3_practice31`. Для установки расширения `btree_gist` роль, запускающая миграции, должна иметь право `CREATE` в этой базе.

Из корня проекта установите зависимости через `poetry install` и настройте подключение в `Lr2/.env` по `Lr2/.env.example`. В текущем PowerShell задайте имя отдельной базы:

```powershell
$env:POSTGRES_PRACTICES_DB = 'lr3_practice31'
poetry run python Lr2/practical_works/manage.py migrate --noinput
poetry run python Lr2/practical_works/manage.py check
poetry run python Lr2/practical_works/manage.py migrate --check
poetry run python Lr2/practical_works/manage.py shell --no-startup -c "from pathlib import Path; exec(Path('Lr3/practice31/queries.py').read_text(encoding='utf-8-sig'))"
Remove-Item Env:POSTGRES_PRACTICES_DB
```

[Скрипт ORM](queries.py) печатает 7 владельцев, 6 машин, 7 удостоверений и 8 записей владения. Один автомобиль Corolla сменяет трёх владельцев. Олег Соколов владел двумя красными автомобилями. Учебные записи опознаются по фиксированным номерам и именам пользователя, поэтому повторный запуск использует тот же набор.

| Запрос | Результат на учебном наборе |
|---|---|
| B1. Марка Toyota | Corolla и Camry |
| B2. Имя Олег | Олег Соколов и Олег Кузнецов |
| B3. Удостоверение по ID владельца | Экземпляр `DriverLicense` № 3100000001 |
| B4. Владельцы красных автомобилей | Анна Волкова, Павел Лебедев и Олег Соколов, каждый один раз |
| B5. Начало владения в 2010 году | Олег Соколов, одна строка |
| C1. Самая ранняя дата выдачи | 2005-06-01 |
| C2. Самая поздняя дата начала владения Corolla | 2021-01-01 |
| C3. Количество машин по водителям | У Олега Соколова 2, у остальных по 1 |
| C4. Количество машин по маркам | Ford 1, Kia 2, Lada 1, Toyota 2 |
| C5. Владельцы по дате выдачи | От Олега Соколова до Павла Лебедева, 7 строк, даты с 2005-06-01 по 2011-06-01 |

[Методичка практики 3.1](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice1/)
