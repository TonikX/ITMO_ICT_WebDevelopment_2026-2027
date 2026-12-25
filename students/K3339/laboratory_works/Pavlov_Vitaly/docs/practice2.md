# Практические работы 2.1–2.3. Django

**Студент:** Павлов Виталий, группа K3339

Проект `django_project_pavlov`, приложение `project_first_app`. База данных SQLite.

## Практика 2.1. Модели, админка, первое представление

Созданы модели автовладельца, автомобиля, владения и водительского удостоверения. Автомобиль и владелец
связаны «многие ко многим» через промежуточную модель `Ownership`, в которой хранятся даты начала
и окончания владения. Все модели зарегистрированы в админке. Представление `owner_detail` выводит
владельца по идентификатору по адресу `/owner/1/`.

`models.py`

```python
from django.contrib.auth.models import AbstractUser
from django.db import models


class CarOwner(AbstractUser):
    birth_date = models.DateField(null=True, blank=True)
    passport = models.CharField(max_length=20, null=True, blank=True)
    address = models.CharField(max_length=200, null=True, blank=True)
    nationality = models.CharField(max_length=50, null=True, blank=True)

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Car(models.Model):
    state_number = models.CharField(max_length=15)
    brand = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)
    # связь многие-ко-многим через таблицу Ownership (там даты владения)
    owners = models.ManyToManyField(CarOwner, through="Ownership", related_name="cars")

    def __str__(self):
        return f"{self.brand} {self.model} ({self.state_number})"


class Ownership(models.Model):
    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE)
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)


class DriverLicense(models.Model):
    LICENSE_TYPES = [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")]

    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE)
    number = models.CharField(max_length=10)
    type = models.CharField(max_length=10, choices=LICENSE_TYPES)
    issue_date = models.DateField()

    def __str__(self):
        return self.number
```

`admin.py`

```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Car, CarOwner, DriverLicense, Ownership


class CarOwnerAdmin(UserAdmin):
    # стандартные блоки полей пользователя + наш блок с данными автовладельца
    fieldsets = list(UserAdmin.fieldsets)
    fieldsets.append(("Автовладелец", {"fields": ["birth_date", "passport", "address", "nationality"]}))


admin.site.register(CarOwner, CarOwnerAdmin)
admin.site.register(Car)
admin.site.register(Ownership)
admin.site.register(DriverLicense)
```

## Практика 2.2. Представления и формы

Список владельцев и форма добавления владельца сделаны на функциях. Список автомобилей, просмотр,
создание, изменение и удаление автомобиля сделаны на классах `ListView`, `DetailView`, `CreateView`,
`UpdateView` и `DeleteView`.

`views.py`

```python
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CarOwnerForm
from .models import Car, CarOwner


def owner_detail(request, owner_id):
    owner = get_object_or_404(CarOwner, pk=owner_id)
    return render(request, "owner.html", {"owner": owner})


def owner_list(request):
    owners = CarOwner.objects.all()
    return render(request, "owner_list.html", {"owners": owners})


def owner_create(request):
    if request.method == "POST":
        form = CarOwnerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("owner_list")
    else:
        form = CarOwnerForm()

    return render(request, "owner_form.html", {"form": form})


class CarListView(ListView):
    model = Car
    template_name = "car_list.html"


class CarDetailView(DetailView):
    model = Car
    template_name = "car_detail.html"


class CarCreateView(CreateView):
    model = Car
    fields = ["state_number", "brand", "model", "color"]
    template_name = "car_form.html"
    success_url = reverse_lazy("car_list")


class CarUpdateView(UpdateView):
    model = Car
    fields = ["state_number", "brand", "model", "color"]
    template_name = "car_form.html"
    success_url = reverse_lazy("car_list")


class CarDeleteView(DeleteView):
    model = Car
    template_name = "car_confirm_delete.html"
    success_url = reverse_lazy("car_list")
```

`urls.py`

```python
from django.urls import path

from . import views

urlpatterns = [
    path("owner/", views.owner_list, name="owner_list"),
    path("owner/create/", views.owner_create, name="owner_create"),
    path("owner/<int:owner_id>/", views.owner_detail, name="owner_detail"),
    path("car/", views.CarListView.as_view(), name="car_list"),
    path("car/create/", views.CarCreateView.as_view(), name="car_create"),
    path("car/<int:pk>/", views.CarDetailView.as_view(), name="car_detail"),
    path("car/<int:pk>/update/", views.CarUpdateView.as_view(), name="car_update"),
    path("car/<int:pk>/delete/", views.CarDeleteView.as_view(), name="car_delete"),
]
```

## Практика 2.3. Владелец как пользователь

Модель `CarOwner` наследуется от `AbstractUser`, в `settings.py` указано
`AUTH_USER_MODEL = 'project_first_app.CarOwner'`. К пользователю добавлены номер паспорта, домашний
адрес и национальность. Новые поля выведены в админке через `fieldsets` и на странице владельца.
Владелец создаётся формой на основе `UserCreationForm`, поэтому пароль сохраняется в виде хеша.

`forms.py`

```python
from django.contrib.auth.forms import UserCreationForm

from .models import CarOwner


class CarOwnerForm(UserCreationForm):
    class Meta:
        model = CarOwner
        fields = [
            "username", "first_name", "last_name", "birth_date",
            "passport", "address", "nationality",
        ]
```

`templates/owner.html`

```html
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Владелец</title>
</head>
<body>
    <h1>{{ owner.last_name }} {{ owner.first_name }}</h1>
    <p>Логин: {{ owner.username }}</p>
    <p>Дата рождения: {{ owner.birth_date }}</p>
    <p>Паспорт: {{ owner.passport }}</p>
    <p>Адрес: {{ owner.address }}</p>
    <p>Национальность: {{ owner.nationality }}</p>
    <h2>Автомобили</h2>
    <ul>
        {% for ownership in owner.ownership_set.all %}
            <li>{{ ownership.car }}: {{ ownership.start_date }} — {{ ownership.end_date|default:"по настоящее время" }}</li>
        {% empty %}
            <li>Автомобилей нет</li>
        {% endfor %}
    </ul>
    <a href="{% url 'owner_list' %}">Все владельцы</a>
</body>
</html>
```

## Вывод

Изучены основы Django: модели и миграции, панель администратора, представления на функциях и на
классах, шаблоны, формы и расширение модели пользователя.
