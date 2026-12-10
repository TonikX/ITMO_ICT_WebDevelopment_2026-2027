# Лабораторная № 2

Табло авиаперелётов. Python 3.10, Django 3.2, PostgreSQL и Jinja2.

## Запуск

В VS Code открой папку Lab 2. Если в папке уже есть .venv и база PostgreSQL запущена, достаточно одной команды в терминале:

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

[Табло](http://127.0.0.1:8000/) · [Django-admin](http://127.0.0.1:8000/admin/)

## Первый запуск на другом компьютере

Создай в PostgreSQL базу lab2 и пользователя lab2 со своим паролем. В терминале задай `$env:POSTGRES_PASSWORD = '<пароль PostgreSQL>'`. Проект подключается к 127.0.0.1:5433. Если PostgreSQL слушает на порту 5432, введи `$env:POSTGRES_PORT = '5432'`.

Для постоянных локальных настроек можно создать файл `.lab2-local.json` рядом с `manage.py`. В нём можно задать `POSTGRES_PASSWORD` и `DJANGO_SECRET_KEY` как строки. Файл исключён из Git. Эти же параметры можно задать через переменные окружения.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py loaddata flights
.\.venv\Scripts\python.exe manage.py createsuperuser
```

## Практики и отчёт

Для практик нужна отдельная база lab2_practice с тем же владельцем. Запуск из той же папки:

```powershell
$practice = '--settings=practice.django_project_vorontsov.settings'
.\.venv\Scripts\python.exe manage.py migrate $practice
.\.venv\Scripts\python.exe manage.py loaddata practice_data $practice
.\.venv\Scripts\python.exe manage.py createsuperuser $practice
.\.venv\Scripts\python.exe manage.py runserver 8001 $practice
```

Отчёт лежит в [report/index.md](report/index.md). Для просмотра через MkDocs:

```powershell
.\.venv\Scripts\python.exe -m pip install mkdocs==1.6.1
.\.venv\Scripts\python.exe -m mkdocs serve -a 127.0.0.1:8002
```
