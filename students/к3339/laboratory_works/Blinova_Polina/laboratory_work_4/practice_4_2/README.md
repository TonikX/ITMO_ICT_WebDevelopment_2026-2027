# Практика 4.2 · Vue.js

Routes `/hi` и `/warriors` реализованы на Vue Router. Компоненты используют Options API, передачу props и событие created. Axios выполняет работу с двумя HTTP-маршрутами из задания. Дополнительно подключён Vuetify.

Два endpoint воспроизведены локальной реализацией DRF с отдельной SQLite-базой по учебному профилю. Прямой доступ к исходному репозиторию курса был недоступен.

Backend:

```bash
cd backend
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py test warriors_app
python manage.py runserver localhost:8000
```

Frontend:

```bash
cd frontend
npm ci
npm run dev
```

На `http://localhost:5173/hi` проверьте Hello. На `/warriors` создайте воина, проследите POST 201 и последующий GET 200. Для проверки артефакта выполните `npm run build`.
