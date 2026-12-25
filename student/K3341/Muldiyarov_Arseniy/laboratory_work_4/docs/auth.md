# Авторизация и профиль

| Метод | URL | Назначение |
|---|---|---|
| POST | /auth/users/ | Регистрация |
| POST | /auth/token/login/ | Получение токена |
| GET | /auth/users/me/ | Текущая учётная запись |
| PATCH | /auth/users/me/ | Изменение email |
| POST | /auth/users/set_username/ | Изменение имени |
| POST | /auth/users/set_password/ | Изменение пароля |
| POST | /auth/token/logout/ | Отзыв токена |

После входа в auth.js сохраняется токен в sessionStorage. Перехватчик Axios
добавляет его в каждый запрос:

```javascript
api.interceptors.request.use(config => {
  if (auth.token) config.headers.Authorization = `Token ${auth.token}`
  return config
})
```

При открытии приложения данные пользователя восстанавливаются через users/me.
Пароль не сохраняется. При выходе токен отзывается на сервере и удаляется
из sessionStorage. После смены пароля требуется новый вход.

В router/index.js проверяется meta.auth и meta.staff. Если гость
пытается открыть личную библиотеку, он перенаправляется на вход.
Обычный пользователь не видит меню управления.

В backend_update/lab4_serializers.py добавлен read-only is_staff в сериализатор
текущего пользователя. Профиль lab4_settings подключает этот сериализатор
и включает отзыв токена при смене пароля. Модели и серверные разрешения
не изменены. Ограничения Vue не заменяют права Django REST Framework.

Локальное приложение работает по HTTP. Для публичного развёртывания
понадобятся HTTPS и отдельная настройка безопасности.
