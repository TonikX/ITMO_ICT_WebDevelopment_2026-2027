# Практика 4.2 — компоненты и роутинг на React

Отдельный учебный клиент, не клиника.

- `src/components/Hello.jsx` — первый компонент, маршрут `/hi`
- `src/pages/WarriorsPage.jsx` — страница: запрос списка и форма создания
- `src/components/WarriorList.jsx` — список получает данные через props
- `src/components/WarriorForm.jsx` — POST и колбэк родителю, чтобы обновить список
- `backend/` — локальный API воинов для этой практики

CORS в `backend` разрешает `http://localhost:5175` и `http://127.0.0.1:5175`.

```bash
cd practice/practice_4_2/backend
python manage.py migrate
python manage.py runserver 8001
```

```bash
cd practice/practice_4_2
npm install
npm run dev
```

Открыть http://127.0.0.1:5175/hi и http://127.0.0.1:5175/warriors.
