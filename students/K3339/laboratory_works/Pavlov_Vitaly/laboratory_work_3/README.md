# Лабораторная работа №3. REST API на Django REST Framework

Павлов Виталий, K3339. Вариант 2 — библиотека. Отчёт: `../docs/lab3.md`.

Запуск:

```text
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
createdb -U postgres library
python manage.py migrate
python manage.py loaddata demo
python manage.py runserver
```

Параметры подключения к PostgreSQL указаны в `library_project/settings.py`.

Пользователь из фикстуры: `librarian` / `library12345` (он же администратор). API: `/api/`, вход в браузере: `/api-auth/login/`.

Тесты: `python manage.py test`.
