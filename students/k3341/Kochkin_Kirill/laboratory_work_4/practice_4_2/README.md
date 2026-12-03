# Практическая работа 4.2

Vue показывает первый компонент на странице `/hi`. На странице `/warriors` можно загрузить список воинов и создать нового через Django REST Framework.

## Локальный запуск

Из каталога `laboratory_work_3/warriors_project` с активным окружением Django:

```sh
python manage.py migrate
python manage.py runserver 127.0.0.1:8890
```

В другом терминале из каталога `laboratory_work_4/practice_4_2`:

```sh
npm ci
npm run dev
```

Откройте `/hi` и `/warriors` по адресу, который Vite напечатает в терминале. Vite перенаправляет запросы `GET` и `POST /war/warriors/list/` в Django. Переменная `WARRIORS_API_URL` позволяет указать адрес Django, если он запущен на другом порту.
