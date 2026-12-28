# Лабораторная работа №2: Работа с сокетами в Python

------------------------------------------

## 1. Выполнение практических заданий

В папке `practical_works/simple_django_web_project` приведен весь код решения практического задания Лабораторной 2, четкое разбиение результатов по практическим заданиям будет здесь

## 1.1 Практическое занятие №2.1

1) Установите Django любым доступным способом.

- Был установлен через командную строку командами:

```
py -m venv tutorial-env
tutorial-env\Scripts\activate.bat
pip install django
django-admin startproject django_project_suslikova
cd django_project_suslikova
python manage.py startapp project_first_app
```

2) Cоздайте модель

Код в файле `models.py`

3) Cоздайте и примените миграции

```
python manage.py makemigrations
python manage.py migrate
```

По результату выполнения команд создалась папка migrations и инересующий нас файл `0001_initial.py`

4) Зарегистрируйте все таблицы модели в admin.py приложения. Создайте суперпользователя.

Код в файле `admin.py`

```
from django.contrib import admin
from .models import Car, DriverLicense, Owner, Ownership


admin.site.register([Owner, Car, Ownership, DriverLicense])
```
Создаем суперпользователя c именем admin и паролем приемлемой сложности (1234password5678)

```
python manage.py createsuperuser
```
![Результат Практического задания 2.1 4](images/subtask1.png)

Запустите сервер и войдите в панель администратора

![Результат Практического задания 2.1 4](images/subtask2.png)

![Результат Практического задания 2.1 4](images/subtask3.png)

Добавьте двух владельцев автомобилей и 4 автомобиля. Свяжите каждого владельца минимум с тремя автомобилями так, чтобы не было пересечений по датам владения и продажи.

![Результат Практического задания 2.1 4](images/subtask4.png)

![Результат Практического задания 2.1 4](images/subtask5.png)

![Результат Практического задания 2.1 4](images/subtask6.png)

5) Создайте в views.py представление, которое выводит из базы данных информацию о владельце автомобиля по его идентификатору.

Код в файле `views.py`

```
from django.shortcuts import get_object_or_404, render

from .models import Owner


def owner_detail(request, owner_id):
    owner = get_object_or_404(Owner, pk=owner_id)
    return render(request, "owner.html", {"owner": owner})
```
Он ищет Владельца по айди и возвращает ощибку 404 если Владельца с таким айди нет

Создаем шаблон templates/owner.html:

```
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <title>Владелец автомобиля</title>
</head>
<body>
    <h1>Владелец автомобиля</h1>
    <p>ID: {{ owner.id_owner }}</p>
    <p>Фамилия: {{ owner.surname }}</p>
    <p>Имя: {{ owner.first_name }}</p>
    <p>Дата рождения: {{ owner.birth_date|date:"d.m.Y H:i" }}</p>
</body>
</html>
```

6) Создайте файл urls.py в папке приложения, подключите его к главному urls.py проекта через include(). Опишите URL-маршрут, который принимает идентификатор владельца и вызывает представление из задания 4.

В `urls.py` проекта и новосозданном для приложения добавляем код из текста задачи добавляем маршрут к Владельцам (cтранице с ними) и запускаем сервер по запрошенному адресу:

![Результат Практического задания 2.1 6](images/subtask7.png)

## 1.2 Практическое занятие №2.2

1) Правильно настройте связь между автомобилем, владением и владельцем. У владения есть дата начала и дата окончания — используйте промежуточную модель

Подключаем ассоциативную сущность `owners` в модель машины (Car), модель Ownership уже была, также добавляем методы из кода перед задаием, так как раньше их не было

Измененный код смотреть в файле `project_first_app/models.py`

Изменения (новое поле) добавляюся миграцией `0002_car_owners.py`

2) Реализуйте вывод всех владельцев функционально (FBV). Добавьте данные минимум о трёх владельцах. Нужны контроллер (views) и шаблоны (templates)

Список владельцев реализован функциональным представлением `owner_list` в `view.py` и шаблоном `owner_list.html`. 

```
def owner_list(request):
    owners = Owner.objects.order_by("surname", "first_name")
    return render(request, "project_first_app/owner_list.html", {"owners": owners})
```

Демонстрационные данные добавляются миграцией `0003_seed_practice2_data`.

Маршрут: `/owners/`; из списка можно перейти на ранее созданную страницу владельца `/owner/{id}`.

Добавляем неоходимые изменения в `urls.py` приложения:

```
urlpatterns = [
    path("owners/", views.owner_list, name="owner_list"),
]
```

![Результат Практического задания 2.2 2](images/subtask8.png)

Как мы видим, выводятся данные о двух ранее добавленных владельцах (см практическое задание 1 пункт 4) и новых добавленных трех, в сумме 5.

3) Реализуйте вывод всех автомобилей, вывод автомобиля по id и обновление на основе классов (CBV). Добавьте данные минимум о трёх автомобилях. Нужны контроллер (views) и шаблоны (templates)

Список автомобилей, просмотр автомобиля по первичному ключу и редактирование реализованы классовыми представлениями `CarListView`, `CarDetailView` и `CarUpdateView` в `view.py`. 

```
class CarListView(ListView):
    model = Car
    template_name = "project_first_app/car_list.html"
    context_object_name = "cars"
    ordering = ("registration_number",)

class CarDetailView(DetailView):
    model = Car
    template_name = "project_first_app/car_detail.html"
    context_object_name = "car"

class CarUpdateView(UpdateView):
    model = Car
    fields = ("registration_number", "make", "model", "color")
    template_name = "project_first_app/car_form.html"
    success_url = reverse_lazy("car_list")
```

Для них созданы шаблоны `car_list.html`, `car_detail.html` и `car_form.html`. Миграция `0003_seed_practice2_data` добавляет три демонстрационных автомобиля.

Маршруты: `/cars/`, `/cars/<id>/` и `/cars/<id>/update/`.

Добавляем неоходимые изменения в `urls.py` приложения:

```
urlpatterns = [
    path("cars/", views.CarListView.as_view(), name="car_list"),
    path("cars/<int:pk>/", views.CarDetailView.as_view(), name="car_detail"),
    path("cars/<int:pk>/update/", views.CarUpdateView.as_view(), name="car_update"),
]
```

![Результат Практического задания 2.2 3](images/subtask9.png)

Как мы видим, выводятся данные о четырех ранее добавленных владельцах (см практическое задание 1 пункт 4) и новых добавленных трех, в сумме 7.

![Результат Практического задания 2.2 3](images/subtask10.png)

![Результат Практического задания 2.2 3](images/subtask11.png)

Изменим цвет машины с серебристого на красный и убедимся, что он изменился:

![Результат Практического задания 2.2 3](images/subtask12.png)

Проверим терминал:

![Результат Практического задания 2.2 3](images/subtask13.png)

4) Реализуйте форму ввода владельца функционально (FBV). Добавьте минимум ещё трёх владельцев через форму. Нужны форма (Form), контроллер (views) и шаблоны (templates)

Для ввода владельца создан файл `forms.py` и форма `OwnerForm`. 

```
from django import forms
from .models import Car, Owner

class OwnerForm(forms.ModelForm):
    class Meta:
        model = Owner
        fields = ("surname", "first_name", "birth_date")
```

FBV `owner_create` в `views.py` показывает пустую форму при GET, проверяет и сохраняет отправленные данные при POST, затем перенаправляет к списку владельцев. 

```
def owner_create(request):
    if request.method == "POST":
        form = OwnerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("owner_list")
    else:
        form = OwnerForm()
    return render(request, "owner_form.html", {"form": form})
```

Шаблон формы — `owner_form.html`, внесены изменения в шаблон `owner_list.html` - кнопка добавить владельца; список доступен по адресу `/owners/`, форма — `/owners/add/`.

Добавляем неоходимые изменения в `urls.py` приложения:

```
urlpatterns = [
    path("owners/add/", views.owner_create, name="owner_create"),
]
```

Данные добавлены через форму (теперь в сумме их в базе 8):

![Результат Практического задания 2.2 4](images/subtask14.png)
![Результат Практического задания 2.2 4](images/subtask15.png)
![Результат Практического задания 2.2 4](images/subtask16.png)


5) Реализуйте форму создания, обновления и удаления автомобиля на основе классов (CBV). Добавьте минимум ещё три автомобиля. Нужны форма (Form), контроллер (views) и шаблоны (templates)

Для создания и обновления автомобиля создана `CarForm` в файле `forms.py`.

```
class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ("registration_number", "make", "model", "color")
```

Классовые представления `CarCreateView`, `CarUpdateView` и `CarDeleteView` в `views.py` реализуют создание, обновление и подтверждаемое удаление.

```
class CarCreateView(CreateView):
    model = Car
    form_class = CarForm
    template_name = "car_form.html"
    success_url = reverse_lazy("car_list")

class CarUpdateView(UpdateView):
    model = Car
    form_class = CarForm
    template_name = "car_form.html"
    success_url = reverse_lazy("car_list")

class CarDeleteView(DeleteView):
    model = Car
    template_name = "car_confirm_delete.html"
    success_url = reverse_lazy("car_list")
```
 
Шаблоны формы и подтверждения: `car_form.html` и `car_confirm_delete.html`, внесены изменения в шаблон `car_list.html` - кнопка удалить автомобиль. 

Маршруты - список: `/cars/`; добавление: `/cars/add/`; изменение и удаление: `/cars/<id>/update/` и `/cars/<id>/delete/`.

Добавляем неоходимые изменения в `urls.py` приложения:

```
urlpatterns = [
    path("cars/add/", views.CarCreateView.as_view(), name="car_create"),
    path("cars/<int:pk>/delete/", views.CarDeleteView.as_view(), name="car_delete"),
]
```

Данные добавлены через форму (теперь в сумме их в базе 10):

![Результат Практического задания 2.2 5](images/subtask17.png)
![Результат Практического задания 2.2 5](images/subtask18.png)
![Результат Практического задания 2.2 5](images/subtask19.png)
![Результат Практического задания 2.2 5](images/subtask20.png)

## 1.3 Практическое занятие №2.3

### Сделайте «Владельца автомобиля» пользователем — расширьте модель пользователя его атрибутами. О пользователе должна храниться следующая информация: номер паспорта, домашний адрес, национальность. Дополнительно: отобразите новые поля пользователя в Django Admin, отредактируйте код из предыдущих работ так, чтобы выводилась информация о пользователях, реализуйте интерфейс создания пользователя с новыми атрибутами.

Это потребует от нас серьезных изменений в моделях. Принято решение выделить отдельно Django-приложение accounts, потому что проект уже имел миграции и данные, а у пользовательской модели должна быть своя начальная миграция (`0001_initial.py`), создающая таблицу accounts_user. Отдельная миграция приложения project_first_app (`0004_move_owner_data_to_users`) переносит существующие учётные записи с сохранением хешей паролей и групп, преобразует прежние записи владельцев Owner в пользовательские записи User и переназначает связи владения и удостоверений. Старым владельцам создаются учётные записи с автоматически созданными именами и отключённым паролем; администраторы сохраняют свои учётные данные. Дополнительные поля старых владельцев остаются пустыми, поскольку ранее они не хранились.

Для расширения стандартной аутентификации создана модель `User` на основе `AbstractUser` в `accounts/models.py`:

```
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    birth_date = models.DateTimeField(null=True, blank=True)
    passport_number = models.CharField(max_length=20, blank=True)
    home_address = models.TextField(blank=True)
    nationality = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username
```
Вносим соответвующие изменения и в `forms.py` чтобы изменить форму ввода владельца, что у нас была раньше (`OwnerForm`) на форму регистрации пользователя `UserRegistrationForm`:

```
from django.contrib.auth.forms import UserCreationForm

from accounts.models import User

class UserRegistrationForm(UserCreationForm):
    passport_number = forms.CharField(max_length=20)
    home_address = forms.CharField(widget=forms.Textarea)
    nationality = forms.CharField(max_length=100)

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "birth_date",
            "passport_number",
            "home_address",
            "nationality",
        )
```

Наследуем базовую форму пользователя, добавляем туда новые атрибуты, импортируем новую модель пользователя, добавляем поля новых атрибутов и переименовываем старые (`surname` в `last_name`)

Так как наша новая модель пользователя User и соответвующая форма заменяет собой модель Owner из основной папки приложения, ее мы удаляем и вносим соответвующие изменения в код: 

- В `views.py` заменяем модель Owner на модель User и форму OwnerForm на новую UserRegistrationForm. Не забываем, что обычные пользователи не должны видель пользователей-администраторов, поэтому фильтруем по `is_superuser=False`

- В `models.py` основной папки приложения импортируем файл настроек `settings.py` для доступа к AUTH_USER_MODEL, ссылкой на который (`settings.AUTH_USER_MODEL`) мы заменяем ранее существовавшие ссылки на `Owner`

Сами мы задаем только дополнительные поля - поля имен, электронной почты и паролей уже входят в `AbstractUser` и наследуются. 

В `settings.py` проекта добавляем `accounts` в ISOLATED_APPS и подключаем модель для авторизации:

```
AUTH_USER_MODEL = 'accounts.User'
```

Не забываем вносить изменения в шаблоны всех страниц, связанных с пользователем - добавляем место под отображение новых полей атрибутов, переименовываем атрибуты, название которых отличалось у `Owner` и `AbstractUser`: `id_owner` в `pk`, `surname` в `last_name`. На страницу регистрации в форму `owner_form` добавляем отображение ошибок валидации регистрационных даных (валидация создана автоматически самим Django и изменяется в файле `settings.py` - если данные не валидны, запись о новом владельце(пользователе) не создастся)

![Результат Практического задания 2.3](images/subtask21.png)
![Результат Практического задания 2.3](images/subtask22.png)

В Django Admin добавлены поля паспорта, домашнего адреса, национальности и даты рождения, а владелец теперь не просто регистрируется. а регистрируется именно как модель учетной записи Django. 

```
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "Владелец автомобиля",
            {"fields": ("birth_date", "passport_number", "home_address", "nationality")},
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Владелец автомобиля",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                )
            },
        ),
    )
    list_display = UserAdmin.list_display + ("passport_number", "nationality")
```

![Результат Практического задания 2.3](images/subtask23.png)
![Результат Практического задания 2.3](images/subtask24.png)

Как мы видим, со стороны администратора владелец теперь действительно отображается как пользователь со всеми соответвующими полями - у старых пользователей, добавленых до возведения владельцев до пользователей, являются пустыми.

# 2. Выполнение основного задания

## Вариант 5

### Описание задания:

Список научных конференций

Интерфейс описывает названия конференций, список тематик, место проведения, период проведения, описание конференций, описание места проведения, условия участия.

Необходимо реализовать следующий функционал:

- Регистрация новых пользователей.
- Просмотр конференций и регистрацию авторов для выступлений. Пользователь должен иметь возможность редактирования и удаления своих регистраций.
- Написание отзывов к конференциям. При добавлении комментариев, должны сохраняться даты конференции, текст комментария, рейтинг (1-10), информация о комментаторе.
- Администратор должен иметь возможность указания результатов выступления (рекомендован к публикации или нет) средствами Django-admin.
- В клиентской части должна формироваться таблица, отображающая всех участников по конференциям.

### Ход работы:

Для начала также, как и в тестовом окружении, в основном окружении мы устанавливаем Django (и остальные `requirements.txt` - `psycopg[binary]` — это зависимость для подключения Python/Django к PostgreSQL, Jinja - шаблонизатор для сайтов) и вышеописанными командами создаем приложение conferences

```
python -m pip install -r requirements.txt
django-admin startproject laboratory_work_2
cd laboratory_work_2
python manage.py startapp conferences
```

Файлы проекта лежат в папке `config`

Нам нужны 5 моделей (смотреть файл `models.py`):

- Тематики конференций (единственный атрибут - название) - можно было бы конечно задать, как атрибут конференции, но лучше отделить, если на тематику конференции может быть навешана потом отдельная логика

- Помещение конференции (место провеения - название, адрес и описание)

- Регистрация спикера (автора для выступления было решено назвать спикером - внешний ключ - ссылка на конкретную конференцию, на которую зарегистрировался пользователь, внешний ключ-ссылка на пользователя - автора, который регистрируется (используется стандартная модель AUTH_USER_MODEL от Django, поэтому эту модель нам отдельно создавать не надо - так как нам не нужно добавлять ей никаких новых атрибутов), )

![Результат Лабораторная 2](images/task1.png)
![Результат Лабораторная 2](images/task2.png)
![Результат Лабораторная 2](images/task3.png)
![Результат Лабораторная 2](images/task4.png)
![Результат Лабораторная 2](images/task5.png)
![Результат Лабораторная 2](images/task6.png)
![Результат Лабораторная 2](images/task7.png)
![Результат Лабораторная 2](images/task8.png)
![Результат Лабораторная 2](images/task9.png)
![Результат Лабораторная 2](images/task10.png)
![Результат Лабораторная 2](images/task11.png)
![Результат Лабораторная 2](images/task12.png)
![Результат Лабораторная 2](images/task13.png)
![Результат Лабораторная 2](images/task14.png)
![Результат Лабораторная 2](images/task15.png)
![Результат Лабораторная 2](images/task16.png)