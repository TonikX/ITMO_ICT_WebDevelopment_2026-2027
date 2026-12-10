# Практическая работа 2.3

## Задание

Сделать «Владельца автомобиля» пользователем и хранить у него номер паспорта, домашний адрес и национальность.

## Выбор способа

Из четырёх способов расширения пользователя выбран `AbstractUser`, как рекомендовано в методичке. Стандартная аутентификация по логину и паролю устраивает, а дополнительные поля удобнее держать в той же таблице, а не в отдельном профиле.

## Модель

```python
class CarOwner(AbstractUser):
    # first_name и last_name уже есть в AbstractUser
    birth_date = models.DateField('Дата рождения', null=True, blank=True)
    passport_number = models.CharField('Номер паспорта', max_length=30, blank=True)
    home_address = models.CharField('Домашний адрес', max_length=255, blank=True)
    nationality = models.CharField('Национальность', max_length=50, blank=True)
```

В `settings.py`:

```python
AUTH_USER_MODEL = 'project_first_app.CarOwner'
```

!!! warning "Проблема с миграциями"
    `AUTH_USER_MODEL` нужно задавать до первой миграции. Так как в практике 2.1 миграции уже были применены, пришлось удалить `db.sqlite3` и файлы миграций приложения и сделать `makemigrations` и `migrate` заново. Данные из админки после этого добавил ещё раз.

## Админка

Чтобы новые поля появились в админке, класс админки наследуется от `UserAdmin`, к его `fieldsets` добавлена своя группа полей:

```python
@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    list_display = ('username', 'last_name', 'first_name', 'passport_number', 'nationality')
    fieldsets = UserAdmin.fieldsets + (
        ('Данные автовладельца', {'fields': ('birth_date', 'passport_number',
                                             'home_address', 'nationality')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Данные автовладельца', {'fields': ('first_name', 'last_name', 'birth_date',
                                             'passport_number', 'home_address', 'nationality')}),
    )
    inlines = [OwnershipInline, LicenseInline]
```

![Пользователь в админке](img/p3_admin_user.png)

## Изменения в старом коде

- `owner.html` и `owner_list.html` теперь показывают паспорт, адрес и национальность.
- Форма создания владельца стала формой создания пользователя (`OwnerForm` на основе `UserCreationForm`), то есть владелец сразу получает логин и пароль.
- Модели `Ownership` и `DriverLicense` ссылаются на `CarOwner`, который теперь и есть модель пользователя.

![Создание пользователя с новыми полями](img/p3_create_user.png)
