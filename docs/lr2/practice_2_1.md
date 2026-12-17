# Практическая работа 2.1. Установка Django и первое приложение

## Что сделал

1. Создал виртуальное окружение `venv`, поставил Django, поднял проект `django_project_kovalev` и приложение `project_first_app`.
2. Описал в `models.py` модели `Car`, `CarOwner`, промежуточную `Ownership` для связи `ManyToManyField` и `DriverLicense`.
3. Прогнал миграции `makemigrations` и `migrate`.
4. Зарегистрировал все 4 модели в `admin.py`, создал суперпользователя и добавил в базу 2 владельцев, 4 машины, права и 6 записей владения так, чтобы даты не пересекались.
5. Сделал view `owner_detail`, шаблон `owner.html` и маршрут `/owner/<int:owner_id>/`.

## Скриншоты

### Все модели в админке

![Админка ПР 2.1](img/lab2/screen1_admin_panel_pw1.png)

### Записи владения автомобилями

![Владения ПР 2.1](img/lab2/screen2_ownerships_pw1.png)

### Страница владельца по id

![Владелец ПР 2.1](img/lab2/screen3_owner.png)