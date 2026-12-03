# Практические работы №4.2 и №4.3

---

## Практическая работа №4.2: Введение во Vue.js, Vue Router, Axios и Vuetify

В ходе выполнения практики изучены:
- Инициализация SPA-приложения на Vue 3 + Vite (`npm create vite`).
- Компонентный подход (`<template>`, `<script>`, `<style scoped>`), передача данных через `props` и генерация событий `emits`.
- Маршрутизация через `vue-router` (`createRouter`, `createWebHistory`).
- Выполнение асинхронных HTTP-запросов `GET` и `POST` через `axios`.
- Подключение библиотеки Material Design UI-компонентов **Vuetify 3** (`vuetify/components`, `vuetify/directives`, `@mdi/font`).

Эти подходы применены в клиентском приложении лабораторной работы №4 (`students/K3341/laboratory_works/Tyunyaev_Nikita/laboratory_work_4/frontend/`).

---

## Практическая работа №4.3: Настройка CORS (Cross-Origin Resource Sharing)

Так как клиентское приложение Vue/Vite работает на отдельном origin (`http://localhost:5173`), а сервер Django REST Framework — на `http://localhost:8000`, браузер блокирует кросс-доменные запросы без явного разрешения со стороны сервера.

### Конфигурация в серверной части ЛР3 (`airport_project/config/settings.py`)

1. Установлен пакет `django-cors-headers` и добавлен в `INSTALLED_APPS`:
```python
INSTALLED_APPS = [
    # ...
    "corsheaders",
    "rest_framework",
    # ...
]
```

2. Добавлен `CorsMiddleware` выше `CommonMiddleware`:
```python
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    # ...
]
```

3. Настроен явный список разрешённых origin'ов (`CORS_ALLOWED_ORIGINS`) и разрешение заголовка `Authorization`:
```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]
CORS_ALLOW_CREDENTIALS = True
```

### Проверка preflight (`OPTIONS`) и рабочих запросов
При отправке сложных запросов (например, `POST`/`PATCH` с `Content-Type: application/json` и заголовком `Authorization: Token ...`) браузер предварительно отправляет `OPTIONS`-запрос, на который Django возвращает `200 OK` с заголовками `Access-Control-Allow-Origin: http://localhost:5173` и `Access-Control-Allow-Credentials: true`, после чего выполняется основной запрос.
