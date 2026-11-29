# HotelBooking

Сайт бронирования отелей на Django 3.2, Jinja2 и PostgreSQL.

## Запуск

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
~~~

Перед запуском заполните параметры PostgreSQL и DJANGO_SECRET_KEY в .env.

## Проверка

~~~bash
python manage.py check
python manage.py test --settings=hotel_booking.test_settings
python manage.py makemigrations --check --dry-run
~~~

## Возможности

- регистрация, вход и выход пользователей;
- каталог отелей с поиском, фильтрами, сортировкой и пагинацией;
- просмотр типов номеров, стоимости, вместимости и удобств;
- создание, изменение и удаление собственных бронирований;
- проверка доступности физического номера на выбранные даты;
- отзывы с периодом проживания и рейтингом от 1 до 10;
- заселение и выселение через действия Django Admin;
- клиентский отчёт для сотрудников о постояльцах за последние 30 дней.
