# Лабораторная работа №3. Зоопарк

Вариант 19. REST API на Django, Django REST Framework и PostgreSQL.

## Запуск

1. Создайте пустую базу `zoo_lab3` в PostgreSQL 14+ и выдайте пользователю базы право устанавливать расширение `btree_gist`.
2. В виртуальном окружении установите зависимости:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Скопируйте `.env.example` в `.env` и заполните реквизиты подключения.
4. Выполните команды:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

API доступен на `http://127.0.0.1:8000`. Миграция применяет `schema.sql`. [Отчёт, список эндпоинтов и примеры запросов](../../../../../docs/lr3/report.md).
