# Практика 4.2 — Vue.js

Запуск фронтенда из этой папки:

```powershell
npm install
npm run dev
```

Запуск учебного API в отдельном терминале:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py runserver localhost:8000
```

Откройте `/hi` и `/warriors` по адресу Vite. На странице воинов GET загружает список, форма отправляет POST и обновляет список после успешного создания. `npm run build` проверяет сборку. CORS разрешён для `localhost:5173` и `127.0.0.1:5173`; при другом порте обновите `backend/practice_settings.py`.
