# Авторизация

Реализована на Djoser с TokenAuthentication

## Как работает на фронте

1. Пользователь отправляет `POST /auth/token/login/` с `{ username, password }`
2. В ответ приходит `{ auth_token }`
3. Токен сохраняется в `localStorage` (`key = "token"`)
4. Axios-интерцептор (`src/api/http.js`) добавляет к каждому запросу заголовок: `Authorization: Token <auth_token>`
5. При `401` токен сбрасывается, пользователь редиректится на `/login`
6. При перезагрузке страницы guard в `router/index.js` вызывает `GET /auth/users/me/`, чтобы подтянуть `user`

## Страницы

### Вход — `/login`

Форма: `username`, `password`  
Отправка: `POST /auth/token/login/`  
Успех → `GET /auth/users/me/` → редирект на `/ascents`

### Регистрация — `/register`

Форма: `username`, `email`, `password`, `re_password`, `full_name`, `role`, `club` (селект из `/api/clubs/`)  
Отправка: `POST /auth/users/`

### Профиль — `/profile`

Просмотр: `username`, `email`, `full_name`, роль (меткой), `club_name`, `phone`, `address`  
Кнопка «Редактировать» открывает диалог с полями `email`, `full_name`, `club`, `phone`, `address`   
Сохранение: `PATCH /auth/users/me/` → обновляется запись в БД, стор обновляет `user` ответом сервера

## Эндпоинты Djoser

| Метод  | URL                   | Назначение            |
|--------|-----------------------|-----------------------|
| POST   | `/auth/users/`        | Регистрация           |
| POST   | `/auth/token/login/`  | Получить токен        |
| POST   | `/auth/token/logout/` | Удалить токен         |
| GET    | `/auth/users/me/`     | Текущий пользователь  |
| PATCH  | `/auth/users/me/`     | Редактировать профиль |
