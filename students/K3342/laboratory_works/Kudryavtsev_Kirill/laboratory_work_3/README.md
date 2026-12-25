# ЛР3. Товарно-сырьевая биржа

Кудрявцев Кирилл, К3342. Вариант 13.

## Запуск

Использовал Python 3.10 и PostgreSQL 15. Из папки `laboratory_work_3` выполните команды для macOS или Linux.

```sh
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Впишите полученный ключ в `.env` как `SECRET_KEY` в одинарных кавычках. Укажите имя своей роли PostgreSQL, пароль, адрес, порт и имя базы. Для примера с ролью `web_lab` и работающим PostgreSQL на порту 5432:

```sh
createdb -h 127.0.0.1 -p 5432 -U web_lab web_lab3
python manage.py migrate
python manage.py runserver 127.0.0.1:9030
```

Для запуска `python manage.py test` роли нужно право создания тестовой базы.

## Первый запрос

Зарегистрируйтесь через `POST /api/auth/users/` и войдите через `POST /api/auth/token/login/`. Оба запроса принимают JSON с полями `username` и `password`. Полученный `auth_token` передайте в заголовке.

```sh
curl -H "Authorization: Token $TOKEN" http://127.0.0.1:9030/api/offices/
```

[Отчёт, адреса API и пример создания партии](../../../../../docs/lr3/report.md)

[Схема базы данных](../../../../../docs/lr3/schema-proposal.md)

[Практики 3.1 и 3.2](../../../../../docs/lr3/practices.md)
