# Лабораторная работа № 2. Сайт туристической фирмы

Грицкевич Константин Олегович, K3341. Вариант 4.

[Задание](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab2/assignment/) · [Отчет](docs/index.md)

В каталоге можно найти тур по стране, городу или названию, забронировать места и оставить отзыв. Свои заявки можно изменить или отменить в личном кабинете. Администратор подтверждает бронирования на сайте или через Django-admin. В отчет по странам попадают только подтвержденные заявки.

## Запуск

На macOS с установленными uv и PostgreSQL 17 достаточно выполнить `./run-local.sh` из папки с `manage.py`. Скрипт создает базу и при первом запуске загружает тестовые данные.

Для ручного запуска нужны Python 3.10 и пустая база PostgreSQL. Параметры подключения задаются через переменные окружения `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER` и `POSTGRES_PASSWORD`.

```sh
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_tours
python manage.py runserver
```

[Сайт](http://127.0.0.1:8000/) · [Django-admin](http://127.0.0.1:8000/admin/)

## Тестовые пользователи

| Роль | Логин | Пароль |
|---|---|---|
| Администратор | `admin` | `admin123` |
| Клиент | `ivan_petrov` | `ivan123` |
| Клиент | `elena_smirnova` | `elena123` |

У `ivan_petrov` есть неподтвержденная заявка на тур в Японию. Если подтвердить ее под учетной записью `admin`, поездка появится в разделе «Продажи».

## Тесты

В активированном окружении выполните `python manage.py test`. После запуска через скрипт используйте `~/.venvs/web-lab2/bin/python manage.py test`. Для создания тестовой базы нужны права `CREATEDB`.
