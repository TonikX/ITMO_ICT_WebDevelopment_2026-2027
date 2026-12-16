# Лабораторная работа 2. Django

Сделала: Леля Сподобаева, К3339

## Что находится в этой папке

Здесь находится вторая лабораторная работа по Django.

Реализован вариант 4: сайт туристической фирмы со списком туров.

Функциональность:

- регистрация новых пользователей;
- вход и выход из аккаунта;
- просмотр списка туров;
- бронирование туров;
- редактирование и удаление своих бронирований;
- отзывы к турам с рейтингом от 1 до 10;
- подтверждение бронирований администратором;
- таблица проданных туров по странам;
- поиск, фильтр по стране и пагинация списка туров.

## Структура

```text
laboratory_work_2/
├── README.md
├── requirements.txt
└── simple_django_web_project/
    ├── manage.py
    ├── simple_django_web_project/
    ├── library/
    └── templates/
```

## Как запустить

1. Установить зависимости:

```bash
pip install -r requirements.txt
```

Перед запуском Django задайте `DJANGO_SECRET_KEY` в окружении. Для новой локальной установки можно сгенерировать ключ. При дальнейших запусках используйте тот же ключ.

```bash
export DJANGO_SECRET_KEY="$(python3 -c 'from secrets import token_urlsafe; print(token_urlsafe(48))')"
```

2. Перейти в папку проекта:

```bash
cd simple_django_web_project
```

3. Выполнить миграции:

```bash
python3 manage.py migrate
```

Если проверять проект на PostgreSQL, перед миграциями можно указать данные подключения:

```bash
export USE_POSTGRES=1
export POSTGRES_DB=tour_agency
export POSTGRES_USER=postgres
export POSTGRES_HOST=localhost
export POSTGRES_PORT=5432
```

Если PostgreSQL запрашивает пароль, задайте `POSTGRES_PASSWORD` в окружении или используйте `~/.pgpass`.

4. Запустить сервер:

```bash
python3 manage.py runserver
```

5. Открыть сайт:

```text
http://127.0.0.1:8000/
```

Админ-панель:

```text
http://127.0.0.1:8000/admin/
```

Через админ-панель можно добавлять туры. Подтверждать бронирования можно в админ-панели или на странице управления бронями, которая видна только администратору.
