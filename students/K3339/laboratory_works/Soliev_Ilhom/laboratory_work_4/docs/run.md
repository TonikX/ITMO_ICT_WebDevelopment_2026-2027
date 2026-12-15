# Запуск

Нужны Node.js 22.18+ или 24.12+, Python 3.10+ и PostgreSQL.

## Сервер (ЛР3)

```bash
cd laboratory_work_3/poultry_farm
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env          # параметры PostgreSQL и CORS
createdb poultry_farm
python manage.py migrate
python manage.py seed_demo    # демо-данные; пароль выводится в консоль
python manage.py runserver localhost:8000
```

Команда `seed_demo` работает только с пустой базой. Она создаёт 3 породы, 4 диеты с рационами по сезонам, 2 цеха с 8 клетками, 30 кур с историей веса и яиц примерно за 100 дней, а также 4 работников. Учётные записи: `director` (директор), `worker_ivanova`, `worker_petrov` и `worker_sidorova`. Пароль можно задать через `--password`, иначе команда сгенерирует его сама.

## Клиент

```bash
cd laboratory_work_4/frontend
npm install
npm run dev          # http://localhost:5173
npm run build        # production-сборка в dist/
```

Адрес API по умолчанию — `http://localhost:8000`. Его можно поменять через переменную `VITE_API_URL`, например в файле `.env.local`. Если клиент открыт на другом адресе, этот адрес нужно добавить в `DJANGO_CORS_ALLOWED_ORIGINS` на сервере.

## Отчёт

```bash
cd laboratory_work_4
mkdocs serve
```

Отчёт публикуется на GitHub Pages через workflow `.github/workflows/docs.yml` при каждом пуше в `main`.
