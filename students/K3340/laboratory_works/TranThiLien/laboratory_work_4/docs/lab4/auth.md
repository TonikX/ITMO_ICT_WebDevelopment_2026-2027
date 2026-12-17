# Авторизация, регистрация и изменение учётных данных

Используются endpoint-ы Djoser из ЛР3. Логика собрана в хранилище `stores/auth.js`.

| Действие | Метод хранилища | Запрос |
| --- | --- | --- |
| Регистрация | `register()` | `POST /auth/users/` → затем вход |
| Вход | `login()` | `POST /auth/token/login/` → `GET /auth/users/me/` |
| Выход | `logout()` | `POST /auth/token/logout/` |
| Личные данные | `updateProfile()` | `PATCH /auth/users/me/` |
| Смена логина | `setUsername()` | `POST /auth/users/set_username/` |
| Смена пароля | `setPassword()` | `POST /auth/users/set_password/` |

## Вход — `/login`

Токен из ответа `{"auth_token": "..."}` сохраняется в Pinia и `localStorage`.
После входа пользователь возвращается на страницу, которую открывал
(параметр `next`). При неверном пароле Djoser отвечает `400`, на форме
выводится «Неверное имя пользователя или пароль».

![Вход](../img/01_login.png)

## Регистрация — `/register`

Поля: имя пользователя, email, пароль и его повтор (совпадение проверяется
на клиенте). Пароль проверяют валидаторы Django: например, слишком простой
или похожий на логин пароль вернётся ошибкой под полем «Пароль».
После успешной регистрации выполняется вход.

![Регистрация](../img/02_register.png)

## Профиль — `/profile`

Три формы:

1. **Личные данные** — имя, фамилия, email. Для этого в Djoser подключён
   сериализатор `LibraryUserSerializer` (`library_project/library_app/auth_serializers.py`),
   логин в нём только для чтения.
2. **Имя пользователя** — новое имя и текущий пароль.
3. **Пароль** — текущий, новый и повтор нового.

Неверный текущий пароль возвращается ошибкой `400` под полем «Текущий пароль».

![Профиль](../img/05_profile.png)

```http
PATCH /auth/users/me/
{"first_name": "Лиен", "last_name": "Чан Тхи", "email": "lien@itmo.ru"}

POST /auth/users/set_password/
{"current_password": "...", "new_password": "..."}          → 204

POST /auth/users/set_username/
{"current_password": "...", "new_username": "lien_tran"}    → 204
```

## Выход

Пункт «Выйти» в меню пользователя удаляет токен на сервере и в браузере.
