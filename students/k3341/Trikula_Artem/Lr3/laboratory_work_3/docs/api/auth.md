# Аутентификация

Все пути этого раздела начинаются с `/api/airport/auth/`. Для запросов с токеном установите заголовок `Authorization: Token <auth_token>`. В Swagger его можно задать через **Authorize**.

## Регистрация, вход и выход

| Метод и путь | Что отправить | Ответ |
|---|---|---|
| `POST users/` | `{"username":"airport_new","email":"airport-new@example.test","password":"Airport-Swagger!2026"}` | `201`, профиль созданного пользователя без пароля |
| `POST token/login/` | `{"username":"airport_demo","password":"Airport-Swagger!2026"}` | `200`, объект `{"auth_token":"…"}` |
| `GET users/me/` | Заголовок с полученным токеном | `200`, текущий профиль с полями `id`, `username`, `email` |
| `POST token/logout/` | Заголовок с токеном, пустое тело | `204`, токен отозван |

Пользователь `airport_demo` появляется после заполнения базы. В первом запросе создаётся отдельный пользователь `airport_new`, поэтому повторная регистрация с этим именем вернёт `400`. Слабый пароль при регистрации и неверная пара имени и пароля при входе тоже дают `400`. Запрос `GET users/me/` без токена, с недействительным или отозванным токеном даёт `401`. После выхода уберите старый заголовок перед анонимными запросами к API.

## Другие маршруты Djoser

| Метод и путь | Назначение |
|---|---|
| `GET users/` | Список доступных пользователю профилей |
| `GET users/{id}/` | Чтение доступного профиля по числовому ключу |
| `PUT`, `PATCH users/{id}/` и `users/me/` | Обновление доступных полей профиля, например `email` |
| `DELETE users/{id}/` и `users/me/` | Удаление доступного профиля с подтверждением `current_password` |
| `POST users/set_password/` | Смена пароля с `current_password` и `new_password` |
| `POST users/set_username/` | Смена имени с `current_password` и `new_username` |
| `POST users/reset_password/` и `users/reset_username/` | Запрос письма сброса по `email` |
| `POST users/reset_password_confirm/` и `users/reset_username_confirm/` | Подтверждение сброса с `uid`, `token` и новым значением |
| `POST users/activation/` и `users/resend_activation/` | Маршруты активации. Письма активации в лабораторной отключены |

Для управления профилями и смены имени или пароля требуется токен. Для сброса в учебной базе UID и токен берутся из письма в консоли Django. Подробные схемы полей и статусов доступны в [Swagger UI](http://127.0.0.1:8000/api/airport/docs/).
