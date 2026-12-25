# Практика 4.2. Список воинов

Кудрявцев Кирилл, К3342, поток WEB 2.3.

Нужны Python 3.10, Node.js 22.12+ и npm. Команды для двух терминалов из папки `practice_4_2`.

### Django

```sh
cd ../simple_django_web_project
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate --settings=practice_settings
python manage.py runserver 127.0.0.1:9041 --settings=practice_settings
```

Профиль `practice_settings` использует отдельную базу SQLite и модели приложения `warriors` из практики 3.2. При первом запуске на этом сервере список пуст.

### Vue

```sh
npm ci
npm run dev
```

Откройте [первый компонент](http://127.0.0.1:5174/hi) и перейдите к [списку воинов](http://127.0.0.1:5174/warriors). Введите имя, выберите расу и нажмите «Создать». После сохранения запись появится в начале списка.

Сборка клиента — `npm run build`.
