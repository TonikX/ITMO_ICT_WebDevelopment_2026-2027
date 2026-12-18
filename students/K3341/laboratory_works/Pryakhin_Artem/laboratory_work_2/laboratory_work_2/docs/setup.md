# Установка и запуск

## Требования

Python 3.10, Docker Desktop или установленный PostgreSQL.

## 1. Создание виртуального окружения

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

## 2. Установка зависимостей

```bash
pip install -r requirements.txt
```

## 3. Настройка окружения

Скопируйте `.env.example` в `.env`. При локальном запуске с Docker Compose значения БД уже соответствуют конфигурации контейнера.

## 4. Запуск PostgreSQL

```bash
docker compose up -d
```

## 5. Создание миграций

```bash
python manage.py makemigrations garage
python manage.py migrate
```

## 6. Создание администратора

```bash
python manage.py createsuperuser
```

Введите логин, email и пароль. Дополнительные поля пользователя также обязательны; если стандартная команда запросит только стандартные поля, заполните дополнительные поля администратора через Django Admin после создания либо используйте создание пользователя через форму сайта.

## 7. Запуск

```bash
python manage.py runserver
```

Сайт: `http://127.0.0.1:8000/`

Админ-панель: `http://127.0.0.1:8000/admin/`

## 8. Документация

```bash
pip install mkdocs
mkdocs serve
```

## 9. Проверка

```bash
python manage.py test
python manage.py check
```

## Примечание по миграциям

Модель `User` является пользовательской моделью аутентификации. Её необходимо использовать с самого начала проекта и выполнить первую миграцию до добавления прикладных данных.
