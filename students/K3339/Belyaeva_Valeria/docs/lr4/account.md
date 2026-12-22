# Вход и профиль

При регистрации пользователь вводит имя, пароль и при необходимости почту. После создания аккаунта форма переключается на вход. При входе Djoser выдаёт токен, клиент загружает профиль и сохраняет токен в `sessionStorage` текущей вкладки.

В профиле доступны три формы. Почту можно сохранить отдельно. Для изменения имени и пароля нужно указать текущий пароль. При выходе Djoser отзывает токен, а клиент очищает сессию.

| Действие | Запрос | Поля |
|---|---|---|
| Регистрация | `POST /auth/users/` | `username`, `password`, `email` |
| Вход | `POST /auth/token/login/` | `username`, `password` |
| Чтение профиля | `GET /auth/users/me/` | — |
| Изменение почты | `PATCH /auth/users/me/` | `email` |
| Изменение имени | `POST /auth/users/set_username/` | `new_username`, `current_password` |
| Изменение пароля | `POST /auth/users/set_password/` | `new_password`, `current_password` |
| Выход | `POST /auth/token/logout/` | — |

Авторизованные запросы передают заголовок `Authorization: Token …`. На стороне Django `django-cors-headers` разрешает запросы к `/api/` и `/auth/` с `localhost:5173` и `127.0.0.1:5173`. Разрешение `school.manage_school` для доступа к школьным данным выдаёт администратор.

![Вход в рабочий кабинет](screenshots/login.png)

Форма входа и регистрации находится в `AccountAccess.vue`. В верхней панели кнопка «Профиль» открывает `AccountProfile.vue`. Вернуться к расписанию можно кнопкой «К школе».

![Настройки профиля](screenshots/account.png)
