# Установка и запуск

Нужны: Python 3.10+, PostgreSQL, Node.js **22.18+** (или 24.12+), npm.

## 1. Серверная часть (Django)

```bash
cd library_project
python -m venv venv
# Windows: venv\Scripts\activate      Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
```

Создайте базу `library_db` в PostgreSQL, скопируйте `.env.example` в `.env`
и укажите пользователя и пароль БД.

```bash
python manage.py makemigrations library_app
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_library        # демонстрационные данные
python manage.py runserver           # http://127.0.0.1:8000
```

Изменения серверной части по сравнению с ЛР3:

Код моделей, сериализаторов, представлений и маршрутов взят из ЛР3 без изменений
(вместе с миграцией `0001_initial.py`, `UTF8JSONRenderer` и настройками `LOGIN_REDIRECT_URL`).

| Файл | Изменение |
| --- | --- |
| `requirements.txt` | добавлен `django-cors-headers` |
| `library_project/settings.py` | `corsheaders` в `INSTALLED_APPS`, `CorsMiddleware`, `CORS_ALLOWED_ORIGINS`; сериализатор пользователя Djoser |
| `library_app/auth_serializers.py` | новый: в профиле можно менять `first_name`, `last_name`, `email` |
| `library_app/services.py` | исправлено закрытие истории залов, если запись открыта в тот же день (иначе `end_date < start_date`) |

## 2. Клиентская часть (Vue)

```bash
cd frontend
npm install
cp .env.example .env        # VITE_API_URL=http://127.0.0.1:8000
npm run dev                 # http://localhost:5173
```

Сборка для проверки: `npm run build`, затем `npm run preview` (`http://localhost:4173`).

## 3. Практическая работа 4.2

Серверная часть — `warriors_project` из практики 3.2 с добавленным CORS
(база SQLite с двумя воинами уже в папке проекта):

```bash
cd practice_4_2/warriors_project
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver          # http://127.0.0.1:8000/war/
```

Клиент:

```bash
cd practice_4_2/vue-project
npm install
npm run dev                         # http://localhost:5173/warriors
```

Оба проекта Django используют порт 8000, поэтому одновременно запускается только один из них.

## 4. Документация

```bash
pip install mkdocs mkdocs-material
mkdocs serve -a 127.0.0.1:8001      # порт 8000 занят Django
```
