# Практическая работа 2.1

## Задание 1. Установка Django

Создал виртуальное окружение, установил Django, создал проект и приложение:

```bash
py -m venv venv
venv\Scripts\activate.bat
pip install django
django-admin startproject django_project_muldiyarov
cd django_project_muldiyarov
python manage.py startapp project_first_app
```

Приложение добавлено в `INSTALLED_APPS` в `settings.py`:

```python
INSTALLED_APPS = [
    ...
    'project_first_app',
]
```

![Структура проекта](img/p1_structure.png)

## Задания 2.1 и 2.2. Модель данных об автовладельцах

По схеме из методички нужно 4 таблицы: автовладелец, автомобиль, владение (ассоциативная сущность между владельцем и машиной, у неё есть свои атрибуты: даты начала и конца) и водительское удостоверение.

В первой версии владелец был обычной моделью:

```python
class CarOwner(models.Model):
    last_name = models.CharField(max_length=30)
    first_name = models.CharField(max_length=30)
    birth_date = models.DateField(null=True, blank=True)
```

Потом в практике 2.3 он стал пользователем (наследником `AbstractUser`), поэтому в итоговом коде модель выглядит иначе, см. [практику 2.3](practice_2_3.md). Остальные модели не менялись:

```python
class Car(models.Model):
    number = models.CharField('Гос. номер', max_length=15)
    brand = models.CharField('Марка', max_length=20)
    model = models.CharField('Модель', max_length=20)
    color = models.CharField('Цвет', max_length=30, null=True, blank=True)
    owners = models.ManyToManyField(CarOwner, through='Ownership', related_name='cars')


class Ownership(models.Model):
    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE)
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания', null=True, blank=True)


class DriverLicense(models.Model):
    TYPES = (
        ('A', 'Мотоциклы'),
        ('B', 'Легковые автомобили'),
        ('C', 'Грузовые автомобили'),
        ('D', 'Автобусы'),
    )
    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE, related_name='licenses')
    number = models.CharField('Номер удостоверения', max_length=10)
    type = models.CharField('Тип', max_length=10, choices=TYPES)
    issue_date = models.DateField('Дата выдачи')
```

Здесь использованы:

- `ForeignKey` для связей один-ко-многим (у владельца несколько удостоверений и несколько записей о владении);
- `ManyToManyField` с параметром `through`, так как у связи «владелец - автомобиль» есть свои поля;
- `choices` для типа удостоверения.

Миграции:

```bash
python manage.py makemigrations
python manage.py migrate
```

![Миграции](img/p1_migrate.png)

## Задание 3. Админ-панель

Все модели зарегистрированы в `admin.py`. Чтобы было удобнее связывать владельцев и машины, добавил инлайны, тогда владения можно заполнять прямо на странице владельца или автомобиля:

```python
class OwnershipInline(admin.TabularInline):
    model = Ownership
    extra = 1


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('number', 'brand', 'model', 'color')
    inlines = [OwnershipInline]


admin.site.register(Ownership)
admin.site.register(DriverLicense)
```

Создал суперпользователя командой `python manage.py createsuperuser`, добавил двух владельцев и 4 автомобиля. Каждый владелец связан минимум с тремя машинами, даты владения не пересекаются.

![Админка, владения](img/p1_admin.png)

## Задание 4. Представление для владельца

```python
def owner_detail(request, owner_id):
    owner = get_object_or_404(CarOwner, pk=owner_id)
    return render(request, 'owner.html', {'owner': owner})
```

Шаблон `templates/owner.html` выводит поля владельца, список его машин через `owner.ownership_set.all` и водительские удостоверения.

## Задание 5. URL

`urls.py` приложения:

```python
urlpatterns = [
    path('owner/<int:owner_id>/', views.owner_detail, name='owner_detail'),
    ...
]
```

Подключение в `urls.py` проекта:

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('project_first_app.urls')),
]
```

Результат по адресу `127.0.0.1:8000/owner/1/`:

![Страница владельца](img/p1_owner.png)
