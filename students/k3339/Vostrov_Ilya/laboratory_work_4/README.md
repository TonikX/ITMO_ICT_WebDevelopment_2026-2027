# ЛР4. Библиотека

[Отчёт](https://willowrussia.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr4/)

## Django · порт 8000

```bash
cd ../laboratory_work_3
source .venv/bin/activate
docker compose up -d --wait
python manage.py migrate
python manage.py runserver
```

## Vue · порт 5173

Из папки ЛР4 во втором терминале

```bash
npm ci
npm run dev
```

[Библиотека](http://localhost:5173/) · [Swagger](http://127.0.0.1:8000/api/swagger/)

Вход по учётной записи ЛР3. Для выдачи книг нужны права сотрудника.

## Практики

- [4.1. JavaScript](http://localhost:5173/practical_works/practice_4_1/)
- [4.2. Vue](http://localhost:5173/practical_works/practice_4_2/) — сервер на порту 8001
- [4.3. CORS](practical_works/practice_4_3/README.md)

Сервер 4.2 из папки ЛР4

```bash
../laboratory_work_3/.venv/bin/python practical_works/practice_4_2/server.py
```
