# Лабораторная работа №2. Простой сайт на Django

Павлов Виталий, K3339. Вариант 2 — доска домашних заданий. Отчёт: `../docs/lab2.md`.

Запуск:

```text
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
createdb -U postgres homework_board
python manage.py migrate
python manage.py loaddata demo
python manage.py runserver
```

Параметры подключения к PostgreSQL указаны в `homework_board/settings.py`.

Тестовые пользователи из фикстуры: учитель `teacher` / `teacher12345`, ученик `ivanov` / `student12345`.
