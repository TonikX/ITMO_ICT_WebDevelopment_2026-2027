# Практическая работа 2.3. Расширение пользователя

## Что сделал

1. Перевел `CarOwner` на `AbstractUser` и прописал `AUTH_USER_MODEL = 'project_first_app.CarOwner'` в `settings.py`.
2. Добавил пользователю поля `passport_number`, `home_address` и `nationality`, а внешние ключи в других моделях переделал на `settings.AUTH_USER_MODEL`.
3. Настроил `CarOwnerAdmin` в `admin.py`, чтобы новые поля отображались и редактировались в админке.
4. Переписал `CarOwnerForm` от `UserCreationForm`, обновил views на `get_user_model()` и вывел новые поля в шаблонах.

## Скриншоты

### Новые поля в админке

![Новые поля в админке](img/lab2/pw3_screen_1_additional_information.png)

### Создание и просмотр пользователей на сайте

![Форма создания пользователя](img/lab2/pw3_screen_2_create_user_form.png)

![Список пользователей](img/lab2/pw3_screen_3_new_user.png)

![Страница пользователя](img/lab2/pw_3_screen_4_page_information_user.png)