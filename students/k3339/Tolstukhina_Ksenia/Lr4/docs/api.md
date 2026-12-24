# Используемые эндпоинты

Базовый URL: `http://localhost:8000`

## Аутентификация (Djoser)

| Метод   | URL                   | Назначение            |
|---------|-----------------------|-----------------------|
| POST    | `/auth/users/`        | Регистрация           |
| POST    | `/auth/token/login/`  | Получить токен        |
| POST    | `/auth/token/logout/` | Удалить токен         |
| GET     | `/auth/users/me/`     | Текущий пользователь  |
| PATCH   | `/auth/users/me/`     | Редактировать профиль |

## Справочники

| Метод  | URL               | Назначение                          |
|--------|-------------------|-------------------------------------|
| GET    | `/api/clubs/`     | Список клубов                       |
| GET    | `/api/mountains/` | Список гор                          |
| POST   | `/api/mountains/` | Создать гору                        |
| GET    | `/api/statuses/`  | Статусы восхождений                 |
| GET    | `/api/incidents/` | Справочник происшествий             |
| POST   | `/api/incidents/` | Создать тип происшествия            |
| GET    | `/api/climbers/`  | Список пользователей (только админ) |

## Восхождения

| Метод  | URL                  | Назначение                                    |
|--------|----------------------|-----------------------------------------------|
| GET    | `/api/ascents/`      | Список восхождений (`AscentDetailSerializer`) |
| GET    | `/api/ascents/{id}/` | Детали восхождения                            |
| POST   | `/api/ascents/`      | Создать восхождение (`AscentSerializer`)      |
| PATCH  | `/api/ascents/{id}/` | Редактировать восхождение                     |
| DELETE | `/api/ascents/{id}/` | Удалить (каскадно удаляет участников)         |

## Участники

| Метод  | URL                       | Назначение                                                                |
|--------|---------------------------|---------------------------------------------------------------------------|
| GET    | `/api/participants/`      | Список участников                                                         |
| POST   | `/api/participants/`      | Создать. Тело: `{ ascent, user_id, is_leader, success, incident, notes }` |
| PATCH  | `/api/participants/{id}/` | Изменить                                                                  |
| DELETE | `/api/participants/{id}/` | Удалить                                                                   |


## Вложенные объекты

| Метод  | URL                            | Назначение                        |
|--------|--------------------------------|-----------------------------------|
| GET    | `/api/mountains/{id}/ascents/` | Гора со всеми восхождениями (1:N) |

## CORS

На бэкенде (`Lr3/alpinist_site/settings.py`):

```python
INSTALLED_APPS += ["corsheaders"]
MIDDLEWARE.insert(0, "corsheaders.middleware.CorsMiddleware")
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
```
