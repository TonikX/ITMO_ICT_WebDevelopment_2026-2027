# Backend гостиничного сервиса — лабораторная №4

Самостоятельная копия backend ЛР3: Django, DRF, PostgreSQL, Djoser.
Добавлен CORS для React-клиента на Vite. Подключена отдельная PostgreSQL-база ЛР4.
Существующие Django-шаблоны и статические файлы сохранены из ЛР3.

## Запуск

Из корня репозитория:

```bash
cd students/K3339/laboratory_works/Petrova_Maria/laboratory_work_4/hotel_api
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

Заполните `.env`: DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT и свой
SECRET_KEY. Создайте отдельную PostgreSQL-базу для ЛР4 и пользователя с правами
на неё, чтобы не изменять данные ЛР3. Реальные секреты в копию не перенесены.

```bash
python manage.py check
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

API номеров: http://127.0.0.1:8000/api/rooms/.
Вход через сессию: `/api-auth/login/`, админка: `/admin/`.
Токен Djoser: POST `/auth/token/login/`; заголовок API:
`Authorization: Token <токен>`. Гостиничный API требует активного `is_staff=True`.
CSRF и существующие права сохранены.

Для новой базы создайте администратора командой `python manage.py createsuperuser`.
Регистрация в интерфейсе даёт доступ только к личному кабинету и открытой части главной.
Запустите [React-клиент](../hotel_frontend/README.md) во втором терминале.
CORS разрешает localhost и 127.0.0.1 на порту 5173.

## Проверка

`python manage.py test` создаёт отдельную тестовую базу PostgreSQL.
Для запуска нужна роль с правом CREATEDB. Проверяются ограничения доступа,
создание и увольнение сотрудника, пересечение дат и выручка на границе кварталов.

## Локальная база ЛР4

Проверьте порт и имя базы в .env. Для существующего кластера Homebrew
на порту 5435 сначала проверьте состояние командой
`/opt/homebrew/opt/postgresql@16/bin/pg_ctl -D /opt/homebrew/var/postgresql@16 status`.
Если это ваш кластер ЛР4 и он остановлен, запустите его.

```bash
/opt/homebrew/opt/postgresql@16/bin/pg_ctl \
  -D /opt/homebrew/var/postgresql@16 \
  -l /tmp/hotel-lab4-postgresql.log \
  -o '-p 5435 -h 127.0.0.1 -k /tmp' start
```

## Управление аккаунтом

| Метод | Маршрут | Назначение |
| --- | --- | --- |
| POST | `/auth/users/` | Регистрация обычного пользователя с `username`, `email` и `password` |
| POST | `/auth/token/login/` | Получение токена по логину и паролю |
| GET | `/auth/current-user/` | Текущий пользователь и признак `is_staff` для React |
| GET, PATCH | `/auth/users/me/` | Чтение профиля и обновление email |
| POST | `/auth/users/set_username/` | Смена логина с `new_username` и `current_password` |
| POST | `/auth/users/set_password/` | Смена пароля с `new_password` и `current_password` |
| POST | `/auth/token/logout/` | Отзыв токена |

## API заселений

`Accommodation` хранит номер, даты и тариф заселения. Записи `Stay` связывают
заселение с одним или несколькими гостями.

- GET `/api/accommodations/` и `/api/stays/` возвращают заселения и связи с гостями.
- POST `/api/check-in/` принимает `room`, массив ID `guests`, `check_in` и
  `planned_check_out` в формате YYYY-MM-DD. Тариф определяется типом номера.
- POST `/api/accommodations/{id}/check-out/` принимает `actual_check_out`
  в формате YYYY-MM-DD. Фактический выезд должен быть позже заселения.
- GET `/api/dashboard/` возвращает статистику на текущую дату. При расчёте
  занятости день выезда исключается из периода проживания. Используется
  фактическая дата выезда, а до её указания действует плановая.

## Демонстрационные данные

Для подготовки новой локальной базы `hotel_lab4` после применения миграций
используется `python manage.py seed_hotel` из `hotel_api/`. Команда проверяет
фактическое имя базы PostgreSQL и добавляет демонстрационные записи
в транзакции. Повторный запуск сохраняет существующие записи, даты и аккаунты.

