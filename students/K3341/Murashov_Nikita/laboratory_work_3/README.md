# Лабораторная работа №3 — Библиотека (Django REST Framework)

**Студент:** Мурашов Никита Александрович, K3341 (Web 2.4)  
**Вариант:** 2 — Библиотека  
**Стек:** Django 5.2, Django REST Framework, Djoser (токенная аутентификация), `drf-spectacular` (OpenAPI 3 / Swagger), `django-filter`, `django-cors-headers`, PostgreSQL 16 (Docker Compose).

---

## Быстрый запуск

```powershell
# 1. Скопировать .env.example -> .env и задать пароли
copy .env.example .env

# 2. Поднять PostgreSQL
docker compose up -d

# 3. Установить зависимости, накатить миграции и заполнить демо-данные
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed

# 4. Запустить сервер
python manage.py runserver 8001
```

После запуска доступны:
- **Swagger UI:** `http://127.0.0.1:8001/api/docs/`
- **ReDoc:** `http://127.0.0.1:8001/api/redoc/`
- **OpenAPI JSON/YAML:** `http://127.0.0.1:8001/api/schema/`
- **Django Admin:** `http://127.0.0.1:8001/admin/`

## Запуск тестов

```powershell
python manage.py test library -v 2
```
