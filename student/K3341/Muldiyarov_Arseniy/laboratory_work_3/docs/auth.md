# Регистрация и авторизация

Djoser подключён в game_library/config/urls.py.
Классы TokenAuthentication и SessionAuthentication определены в config/settings.py.
Токен хранится в таблице authtoken_token. Пароли хешируются средствами Django.

| Метод | URL | Назначение |
|---|---|---|
| POST | /auth/users/ | Регистрация |
| POST | /auth/token/login/ | Получить токен |
| GET | /auth/users/me/ | Текущий пользователь |
| POST | /auth/token/logout/ | Удалить токен |

В браузере можно открыть /auth/users/ и зарегистрировать пользователя через форму DRF.
Вход по сессии для удобства браузерной проверки: /api-auth/login/.
Для проверки токенов в терминале (сервер должен работать на порту 8004):

```bash
curl -X POST http://127.0.0.1:8004/auth/users/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"player1","password":"Demo_Password_2026!"}'

curl -X POST http://127.0.0.1:8004/auth/token/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"player1","password":"Demo_Password_2026!"}'
```

![Получение информации о текущем пользователе](images/lr3_current_user.png)

*Получение информации о текущем пользователе.*

Вывод второго запроса содержит auth_token. Скопировать полученное значение:

```bash
TOKEN='вставить_полученный_токен'
curl http://127.0.0.1:8004/auth/users/me/ -H "Authorization: Token $TOKEN"
curl http://127.0.0.1:8004/api/library/ -H "Authorization: Token $TOKEN"
curl -X POST http://127.0.0.1:8004/auth/token/logout/ -H "Authorization: Token $TOKEN"
```

После выхода старый токен перестаёт действовать. Приведённые пароль и логин —
только пример для локальной проверки; реальные токены и пароли не публикуются.
