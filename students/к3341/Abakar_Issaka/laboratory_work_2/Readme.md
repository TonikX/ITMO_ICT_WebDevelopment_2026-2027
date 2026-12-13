# Лабораторная работа №2. Django-проект «Список отелей»

**Студент:** Абакар Иссака Малли, группа К3341
**Вариант:** 1 — Список отелей
**Стек:** Python 3.12, Django 6.1, PostgreSQL 16, Jinja2, Bootstrap 5.3

## Цель работы

Освоить разработку веб-приложений на фреймворке Django: модели и миграции, админ-панель, представления (FBV и CBV), формы, шаблоны, аутентификация и расширение модели пользователя. На основе полученных навыков реализовать веб-сайт «Список отелей» с PostgreSQL, шаблонизатором Jinja2, пагинацией, фильтрацией, поиском и разграничением прав доступа на клиентской части.

Работа состоит из двух частей:

1. практические работы 2.1–2.3 (проект «автовладельцы»);
2. индивидуальное задание — вариант 1 «Список отелей».

---

# Часть 1. Практические работы 2.1–2.3 (автовладельцы)

## 1.1. Установка Django и создание проекта (практика 2.1)

Создано виртуальное окружение, установлен Django, создан проект и приложение:

```bash
python3 -m venv venv
source venv/bin/activate
pip install django
django-admin startproject django_project_abakar
cd django_project_abakar
python manage.py startapp project_first_app
```

Имя проекта — `django_project_abakar`, имя приложения — `project_first_app`.

## 1.2. Модели данных (практики 2.1, 2.2, 2.3)

Так как в практике 2.3 владелец автомобиля должен стать пользователем системы, а `AUTH_USER_MODEL` необходимо задавать **до первой миграции**, модель владельца сразу создана на основе `AbstractUser`. Дополнительные поля: дата рождения, номер паспорта, домашний адрес, национальность. Связь «многие ко многим» между автомобилем и владельцем реализована через ассоциативную модель `Ownership` (с датами начала и окончания владения).

```python
from django.contrib.auth.models import AbstractUser
from django.db import models


class CarOwner(AbstractUser):
    """Владелец автомобиля = пользователь системы (практика 2.3)."""
    birth_date = models.DateField(null=True, blank=True)
    passport_number = models.CharField(max_length=20, blank=True)
    home_address = models.CharField(max_length=255, blank=True)
    nationality = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f'{self.last_name} {self.first_name}'.strip() or self.username


class Car(models.Model):
    state_number = models.CharField(max_length=15, unique=True)
    brand = models.CharField(max_length=20)
    model_name = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)
    owners = models.ManyToManyField(CarOwner, through='Ownership')

    def __str__(self):
        return f'{self.brand} {self.model_name} ({self.state_number})'


class Ownership(models.Model):
    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE)
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)


class DriverLicense(models.Model):
    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE)
    license_number = models.CharField(max_length=10)
    license_type = models.CharField(max_length=10)
    issue_date = models.DateField()
```

В `settings.py` приложение добавлено в `INSTALLED_APPS`, а пользовательская модель подключена строкой:

```python
AUTH_USER_MODEL = 'project_first_app.CarOwner'
```

Миграции созданы и применены командами:

```bash
python manage.py makemigrations
python manage.py migrate
```

## 1.3. Админ-панель (практика 2.1, задание 3 и практика 2.3)

Все модели зарегистрированы в `admin.py`. Для модели пользователя использован `UserAdmin`, расширенный новыми полями, поэтому поля «паспорт», «адрес», «национальность» отображаются в админ-панели.

```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CarOwner, Car, Ownership, DriverLicense

EXTRA = ('birth_date', 'passport_number', 'home_address', 'nationality')


@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Дополнительно', {'fields': EXTRA}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Дополнительно', {'fields': EXTRA}),)


admin.site.register(Car)
admin.site.register(Ownership)
admin.site.register(DriverLicense)
```

Создан суперпользователь (`python manage.py createsuperuser`), через админ-панель добавлено несколько владельцев и четыре автомобиля. Каждый владелец связан минимум с тремя автомобилями, периоды владения одного автомобиля не пересекаются.

![Главная страница админ-панели](img/p1_admin.png)

![Список владельцев в админ-панели](img/p2_owners_admin.png)

![Список автомобилей в админ-панели](img/p3_cars_admin.png)

![Список владений (Ownership) с датами начала и окончания](img/p4_ownership_admin.png)

## 1.4. Представление и маршрутизация (практика 2.1, задания 4–5)

Представление выводит информацию о владельце по его идентификатору:

```python
def owner_detail(request, owner_id):
    owner = get_object_or_404(CarOwner, pk=owner_id)
    return render(request, 'owner.html', {'owner': owner})
```

Маршрут приложения подключён к главному `urls.py` проекта через `include()`:

```python
# django_project_abakar/urls.py
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('project_first_app.urls')),
]

# project_first_app/urls.py
urlpatterns = [
    path('owner/<int:owner_id>/', views.owner_detail, name='owner_detail'),
    ...
]
```

Шаблон `templates/owner.html`:

```html
<h1>{{ owner }}</h1>
<p>Логин: {{ owner.username }}</p>
<p>Дата рождения: {{ owner.birth_date }}</p>
<p>Номер паспорта: {{ owner.passport_number }}</p>
<p>Адрес: {{ owner.home_address }}</p>
<p>Национальность: {{ owner.nationality }}</p>
```

![Страница владельца /owner/<id>/](img/p5_owner_page.png)

## 1.5. Представления и формы (практики 2.2 и 2.3)

**Функциональные представления (FBV)** — список владельцев и форма добавления владельца. Форма наследуется от `ModelForm`; пароль сохраняется в хэшированном виде через `set_password`:

```python
class OwnerForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label='Пароль')

    class Meta:
        model = CarOwner
        fields = ['username', 'password', 'first_name', 'last_name',
                  'birth_date', 'passport_number', 'home_address', 'nationality']
        widgets = {'birth_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


def owner_list(request):
    owners = CarOwner.objects.all()
    return render(request, 'owner_list.html', {'owners': owners})


def owner_create(request):
    if request.method == 'POST':
        form = OwnerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('owner_list')
    else:
        form = OwnerForm()
    return render(request, 'owner_form.html', {'form': form})
```

**Представления на основе классов (CBV)** — вывод списка автомобилей, автомобиля по id, создание, обновление и удаление:

```python
class CarListView(ListView):
    model = Car
    template_name = 'car_list.html'


class CarDetailView(DetailView):
    model = Car
    template_name = 'car_detail.html'


class CarCreateView(CreateView):
    model = Car
    fields = ['state_number', 'brand', 'model_name', 'color']
    template_name = 'car_form.html'
    success_url = reverse_lazy('car_list')


class CarUpdateView(UpdateView):
    model = Car
    fields = ['state_number', 'brand', 'model_name', 'color']
    template_name = 'car_form.html'
    success_url = reverse_lazy('car_list')


class CarDeleteView(DeleteView):
    model = Car
    template_name = 'car_confirm_delete.html'
    success_url = reverse_lazy('car_list')
```

Маршруты:

```python
urlpatterns = [
    path('owners/', views.owner_list, name='owner_list'),
    path('owner/create/', views.owner_create, name='owner_create'),
    path('owner/<int:owner_id>/', views.owner_detail, name='owner_detail'),

    path('cars/', views.CarListView.as_view(), name='car_list'),
    path('car/create/', views.CarCreateView.as_view(), name='car_create'),
    path('car/<int:pk>/', views.CarDetailView.as_view(), name='car_detail'),
    path('car/<int:pk>/update/', views.CarUpdateView.as_view(), name='car_update'),
    path('car/<int:pk>/delete/', views.CarDeleteView.as_view(), name='car_delete'),
]
```

Страница автомобиля выводит историю владения через связь `ownership_set`:

```html
<ul>
  {% for o in object.ownership_set.all %}
    <li>{{ o.owner }}: {{ o.start_date }} — {{ o.end_date|default:"по настоящее время" }}</li>
  {% empty %}
    <li>Владельцев нет</li>
  {% endfor %}
</ul>
```

Через формы добавлено не менее трёх новых владельцев (FBV) и не менее трёх новых автомобилей (CBV).

![Список владельцев (FBV)](img/p6_owner_list.png)

![Форма создания владельца с новыми атрибутами пользователя (FBV, практика 2.3)](img/p7_owner_create.png)

![Список автомобилей (CBV)](img/p8_car_list.png)

![Страница автомобиля с историей владения (CBV)](img/p9_car_detail.png)

![Форма обновления автомобиля (CBV)](img/p10_car_update.png)

![Страница подтверждения удаления автомобиля (CBV)](img/p11_car_delete.png)

## 1.6. Расширение модели пользователя (практика 2.3)

Выбран способ расширения через `AbstractUser`: он сохраняет стандартную аутентификацию Django и добавляет поля непосредственно в таблицу пользователей без отдельной таблицы-профиля. В результате «Владелец автомобиля» является пользователем системы и хранит номер паспорта, домашний адрес и национальность. Новые поля:

- отображаются в Django Admin (`UserAdmin` + `fieldsets`);
- выводятся на странице владельца `owner.html`;
- вводятся в интерфейсе создания пользователя (`OwnerForm`, страница `/owner/create/`).

---

# Часть 2. Вариант 1 — Список отелей

## 2.1. Постановка задачи

Необходимо учитывать название отеля, владельца отеля, адрес, описание, типы номеров, стоимость, вместимость, удобства. Реализовать:

- регистрацию новых пользователей;
- просмотр и резервирование номеров, редактирование и удаление пользователем своих резервирований;
- написание отзывов к номерам (период проживания, текст, рейтинг 1–10, информация о комментаторе);
- заселение и выселение пользователей администратором средствами Django-admin;
- таблицу постояльцев отеля за последний месяц в клиентской части.

Дополнительно для максимального балла: оформление CSS, пагинация, фильтрация и поиск по постраничным объектам, разграничение прав администратора и пользователя на клиентской части.

## 2.2. Структура проекта

```
hotel_project/
├── manage.py
├── requirements.txt
├── .env.example
├── hotel_site/            # настройки проекта
│   ├── settings.py
│   ├── urls.py
│   └── jinja2.py          # окружение Jinja2 (url, фильтры, querystring)
└── hotels/                # приложение
    ├── models.py
    ├── admin.py
    ├── forms.py
    ├── views.py
    ├── views_reservations.py
    ├── urls.py
    ├── tests.py
    ├── jinja2/hotels/     # шаблоны Jinja2
    └── management/commands/seed_demo.py
```

Архитектура соответствует паттерну MVT (MVC): модели — `models.py`, контроллеры — `views.py` и `urls.py`, шаблоны — `jinja2/hotels/*.html`.

## 2.3. База данных PostgreSQL

Используется PostgreSQL 16. Параметры подключения читаются из файла `.env` (он не попадает в репозиторий; образец — `.env.example`):

```
DB_NAME=hotels_db
DB_USER=mac
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=5433
```

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'hotels_db'),
        'USER': os.getenv('DB_USER', 'postgres'),
        'PASSWORD': os.getenv('DB_PASSWORD', ''),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}
```

Драйвер — `psycopg` 3. База создана командой `createdb -p 5433 hotels_db`.

## 2.4. Модели данных

| Модель | Назначение | Основные поля и связи |
|---|---|---|
| `Owner` | владелец отеля | ФИО, телефон, email |
| `Hotel` | отель | название, **владелец** (FK → Owner), город, адрес, описание |
| `Amenity` | удобство | название (уникальное) |
| `RoomType` | тип номера | название (уникальное), описание |
| `Room` | номер | **отель** (FK), номер комнаты, **тип** (FK), стоимость за ночь, вместимость, **удобства** (M2M → Amenity), описание |
| `Reservation` | бронирование | **гость** (FK → User), **номер** (FK), даты заезда/выезда, число гостей, статус, время фактического заселения/выселения |
| `Review` | отзыв | **автор** (FK → User), **номер** (FK), период проживания, текст, рейтинг 1–10 |

Связи: Owner 1—N Hotel, Hotel 1—N Room, RoomType 1—N Room, Room N—M Amenity, User 1—N Reservation, Room 1—N Reservation, User 1—N Review, Room 1—N Review.

Фрагмент `models.py` — номер, бронирование и отзыв с валидацией:

```python
class Room(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE,
                              related_name='rooms', verbose_name='Отель')
    number = models.CharField('Номер комнаты', max_length=10)
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT,
                                  related_name='rooms', verbose_name='Тип номера')
    price = models.DecimalField('Стоимость за ночь, ₽', max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0.01)])
    capacity = models.PositiveSmallIntegerField(
        'Вместимость', validators=[MinValueValidator(1), MaxValueValidator(10)])
    amenities = models.ManyToManyField(Amenity, blank=True, related_name='rooms',
                                       verbose_name='Удобства')
    description = models.TextField('Описание', blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['hotel', 'number'],
                                    name='unique_room_number_in_hotel'),
        ]


class Reservation(models.Model):
    class Status(models.TextChoices):
        BOOKED = 'booked', 'Забронирован'
        CHECKED_IN = 'checked_in', 'Заселён'
        CHECKED_OUT = 'checked_out', 'Выселен'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='reservations', verbose_name='Гость')
    room = models.ForeignKey(Room, on_delete=models.CASCADE,
                             related_name='reservations', verbose_name='Номер')
    check_in = models.DateField('Дата заезда')
    check_out = models.DateField('Дата выезда')
    guests = models.PositiveSmallIntegerField('Количество гостей', default=1,
                                              validators=[MinValueValidator(1)])
    status = models.CharField('Статус', max_length=20, choices=Status.choices,
                              default=Status.BOOKED)
    checked_in_at = models.DateTimeField('Фактически заселён', null=True, blank=True)
    checked_out_at = models.DateTimeField('Фактически выселен', null=True, blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    def clean(self):
        if not (self.check_in and self.check_out and self.room_id):
            return
        if self.check_out <= self.check_in:
            raise ValidationError('Дата выезда должна быть позже даты заезда.')
        if self.guests and self.guests > self.room.capacity:
            raise ValidationError(f'В этом номере максимум {self.room.capacity} гостей.')
        if self.status != self.Status.CHECKED_OUT:
            overlap = Reservation.objects.filter(
                room_id=self.room_id,
                status__in=[self.Status.BOOKED, self.Status.CHECKED_IN],
                check_in__lt=self.check_out,
                check_out__gt=self.check_in,
            ).exclude(pk=self.pk)
            if overlap.exists():
                raise ValidationError('Номер уже занят на выбранные даты.')


class Review(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                               related_name='reviews', verbose_name='Автор')
    room = models.ForeignKey(Room, on_delete=models.CASCADE,
                             related_name='reviews', verbose_name='Номер')
    stay_from = models.DateField('Проживал с')
    stay_to = models.DateField('Проживал по')
    text = models.TextField('Текст отзыва')
    rating = models.PositiveSmallIntegerField(
        'Рейтинг (1–10)', validators=[MinValueValidator(1), MaxValueValidator(10)])
    created_at = models.DateTimeField('Создано', auto_now_add=True)
```

Метод `Reservation.clean()` защищает от трёх ошибок: некорректные даты, превышение вместимости и пересечение с другими бронированиями того же номера. Он вызывается и в формах клиентской части, и в админ-панели.

Для пользователей используется стандартная модель Django `User` (`settings.AUTH_USER_MODEL`).

## 2.5. Админ-панель: заселение и выселение

В `admin.py` зарегистрированы все модели; у номеров, отелей и бронирований настроены `list_display`, `list_filter` и `search_fields`. Для модели бронирования добавлены два действия администратора — «Заселить» и «Выселить»:

```python
@admin.action(description='Заселить выбранных гостей')
def check_in_guests(modeladmin, request, queryset):
    count = queryset.filter(status=Reservation.Status.BOOKED).update(
        status=Reservation.Status.CHECKED_IN, checked_in_at=timezone.now())
    modeladmin.message_user(request, f'Заселено гостей: {count}', messages.SUCCESS)


@admin.action(description='Выселить выбранных гостей')
def check_out_guests(modeladmin, request, queryset):
    count = queryset.filter(status=Reservation.Status.CHECKED_IN).update(
        status=Reservation.Status.CHECKED_OUT, checked_out_at=timezone.now())
    modeladmin.message_user(request, f'Выселено гостей: {count}', messages.SUCCESS)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('user', 'room', 'check_in', 'check_out', 'guests', 'status',
                    'checked_in_at', 'checked_out_at')
    list_filter = ('status', 'room__hotel')
    search_fields = ('user__username', 'user__last_name', 'room__hotel__name')
    actions = [check_in_guests, check_out_guests]
```

Заселить можно только бронирование со статусом «Забронирован», выселить — только «Заселён». При заселении и выселении фиксируется фактическое время (`checked_in_at`, `checked_out_at`).

![Выбор действия «Заселить выбранных гостей» в админ-панели](img/h1_admin_actions.png)

![Результат действия: сообщение «Заселено гостей: 1»](img/h2_admin_result.png)

## 2.6. Шаблонизатор Jinja2

Для клиентской части подключён шаблонизатор **Jinja2** рядом со стандартным (он остаётся для админ-панели Django). В `settings.py` указаны два движка шаблонов:

```python
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {'context_processors': [...]},
    },
    {
        'BACKEND': 'django.template.backends.jinja2.Jinja2',
        'APP_DIRS': True,
        'OPTIONS': {
            'environment': 'hotel_site.jinja2.environment',
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]
```

Шаблоны Jinja2 находятся в папке `hotels/jinja2/hotels/`. В файле `hotel_site/jinja2.py` создано окружение: добавлена функция `url` (аналог `{% url %}`), пользовательские фильтры `money` (форматирование цены), `dfmt` и `dtfmt` (даты) и функция `querystring`, которая сохраняет параметры фильтров при переходе между страницами пагинации.

```python
def environment(**options):
    env = Environment(**options)
    env.globals.update({
        'static': staticfiles_storage.url,
        'url': reverse,
        'querystring': querystring,
    })
    env.filters['money'] = money
    env.filters['dfmt'] = dfmt
    env.filters['dtfmt'] = dtfmt
    return env
```

Основные отличия синтаксиса Jinja2 от шаблонов Django, учтённые в работе:

| Django Template Language | Jinja2 |
|---|---|
| `{% url 'name' pk %}` | `{{ url('name', args=[pk]) }}` |
| `{% csrf_token %}` | `{{ csrf_input }}` |
| `{{ user.get_full_name }}` | `{{ user.get_full_name() }}` (методы вызываются со скобками) |
| `{% for %}…{% empty %}` | `{% for %}…{% else %}` |
| `{{ x\|default:"-" }}` | `{{ x or '-' }}` |
| `{% include %}` / макросы | `{% from '…' import … %}` и `{% macro %}` |

Базовый шаблон `base.html` содержит навигацию, вывод сообщений и подключение Bootstrap 5, остальные шаблоны наследуются от него через `{% extends %}`.

## 2.7. Клиентская часть

### Регистрация и вход

Форма регистрации наследуется от `UserCreationForm` и дополнительно запрашивает имя, фамилию и email. После успешной регистрации пользователь автоматически входит в систему. Вход и выход реализованы стандартными `LoginView` и `LogoutView` (выход выполняется POST-запросом).

```python
class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label='Имя', max_length=150)
    last_name = forms.CharField(label='Фамилия', max_length=150)
    email = forms.EmailField(label='Email')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')
```

![Форма регистрации](img/h5_register.png)

### Список отелей: поиск, фильтр, пагинация

Для каждого отеля с помощью агрегатов считаются число номеров, минимальная цена и средний рейтинг. Поиск выполняется по названию, адресу и описанию, фильтр — по городу. Результат разбивается на страницы.

```python
def hotel_list(request):
    hotels = Hotel.objects.select_related('owner').annotate(
        rooms_count=Count('rooms', distinct=True),
        min_price=Min('rooms__price'),
        avg_rating=Avg('rooms__reviews__rating'),
    )
    q = request.GET.get('q', '').strip()
    city = request.GET.get('city', '').strip()
    if q:
        hotels = hotels.filter(
            Q(name__icontains=q) | Q(address__icontains=q) | Q(description__icontains=q))
    if city:
        hotels = hotels.filter(city=city)

    paginator = Paginator(hotels.order_by('name'), HOTELS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))
    ...
```

![Список отелей с пагинацией](img/h3_hotels.png)

![Поиск по списку отелей](img/h4_hotels_search.png)

### Список номеров: фильтры и пагинация

Номера можно фильтровать по отелю, типу, диапазону цены, минимальной вместимости, набору удобств, а также по доступности на выбранные даты (исключаются номера, на которые уже есть активные бронирования). Фильтр доступности реализован подзапросом `Exists`:

```python
if check_in and check_out and check_in < check_out:
    busy = Reservation.objects.filter(
        room=OuterRef('pk'),
        status__in=[Reservation.Status.BOOKED, Reservation.Status.CHECKED_IN],
        check_in__lt=check_out, check_out__gt=check_in)
    rooms = rooms.filter(~Exists(busy))
```

Выбранные значения фильтров сохраняются при переходе по страницам благодаря функции `querystring`.

![Список номеров с фильтрами и пагинацией](img/h6_rooms_filters.png)

### Страница номера: бронирование и отзывы

На странице номера отображаются описание, удобства, средний рейтинг, форма бронирования и постраничный список отзывов с формой нового отзыва. Неавторизованному пользователю вместо форм показывается приглашение войти.

Проверки бронирования: дата заезда не в прошлом, дата выезда позже даты заезда, число гостей не больше вместимости, номер не занят на выбранные даты. Проверки отзыва: рейтинг от 1 до 10, окончание проживания не раньше начала и не в будущем. В отзыве сохраняются период проживания, текст, рейтинг и автор.

![Страница номера: отзыв сохранён](img/h7_room_detail.png)

![Попытка повторного бронирования занятого номера](img/h8_double_booking.png)

### Мои бронирования: редактирование и удаление

Пользователь видит только свои бронирования (фильтр по статусу, пагинация). Изменять и удалять можно только бронирование со статусом «Забронирован», и только своё: чужое бронирование возвращает ошибку 404.

```python
@login_required
def reservation_edit(request, pk):
    res = get_object_or_404(Reservation.objects.select_related('room__hotel'),
                            pk=pk, user=request.user)
    if res.status != Reservation.Status.BOOKED:
        messages.error(request, 'Изменить можно только бронирование со статусом «Забронирован».')
        return redirect('my_reservations')
    form = ReservationForm(request.POST or None, instance=res, room=res.room, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Бронирование изменено.')
        return redirect('my_reservations')
    return render(request, 'hotels/reservation_form.html', {'form': form, 'reservation': res})
```

![Мои бронирования](img/h9_my_reservations.png)

![Форма редактирования бронирования](img/h10_edit_reservation.png)

### Таблица постояльцев за последний месяц

Таблица содержит гостей, которые были заселены и либо ещё проживают, либо выселены в течение последних 30 дней. Поддерживаются фильтр по отелю, поиск по имени гостя и пагинация.

```python
now = timezone.now()
month_ago = now - timedelta(days=30)
qs = Reservation.objects.filter(
    status__in=[Reservation.Status.CHECKED_IN, Reservation.Status.CHECKED_OUT],
    checked_in_at__isnull=False, checked_in_at__lte=now,
).filter(
    Q(checked_out_at__isnull=True) | Q(checked_out_at__gte=month_ago)
).select_related('user', 'room__hotel')
```

Таблица доступна авторизованным пользователям; сотрудникам дополнительно показывается колонка со ссылкой на запись в админ-панели.

![Таблица постояльцев за последний месяц](img/h11_guests_table.png)

### Разграничение прав администратора и пользователя

Разграничение выполнено на клиентской части (условия `{% if user.is_staff %}` в шаблонах и проверки в представлениях):

- пункты меню «Админ-панель» и «Все бронирования» видны только сотрудникам (`is_staff`);
- страница `/staff/reservations/` со всеми бронированиями всех гостей доступна только сотрудникам; обычному пользователю возвращается **403 Forbidden**, анонимному — перенаправление на вход;
- «Мои бронирования», «Постояльцы за месяц», редактирование и удаление требуют входа (`@login_required`);
- в таблице постояльцев колонка «Админка» отображается только сотрудникам;
- пользователь может изменять и удалять только собственные бронирования.

```html
{% if user.is_authenticated %}
  <a class="nav-link" href="{{ url('my_reservations') }}">Мои бронирования</a>
  {% if user.is_staff %}
    <a class="nav-link" href="{{ url('staff_reservations') }}">Все бронирования</a>
  {% endif %}
{% endif %}
```

![Страница «Все бронирования» для администратора](img/h13_staff_admin.png)

![Доступ обычного пользователя к странице сотрудников запрещён (403)](img/h14_forbidden.png)

### Оформление

Интерфейс оформлен с помощью CSS-фреймворка Bootstrap 5 (подключён через CDN): адаптивная сетка, карточки, таблицы, формы, значки статусов и компонент пагинации.

## 2.8. Демонстрационные данные

Для проверки создана команда управления `seed_demo`:

```bash
python manage.py seed_demo
```

Она создаёт три отеля с владельцами, пять типов удобств, четыре типа номеров, 15 номеров, четырёх гостей, администратора, бронирования во всех статусах (в том числе заселённые и выселенные в течение последнего месяца и более месяца назад) и отзывы.

## 2.9. Автоматические тесты

Написано 25 тестов (`hotels/tests.py`), проверяющих:

- модель `Reservation`: пересечение дат, смежные даты, вместимость, порядок дат;
- регистрацию и автоматический вход;
- бронирование, отказ при повторном бронировании, запрет бронирования анонимному пользователю;
- редактирование и удаление своих бронирований, недоступность чужих, запрет удаления заселённого бронирования;
- отзывы: сохранение корректного, отклонение рейтинга вне диапазона 1–10 и периода проживания в будущем;
- таблицу постояльцев за месяц (старые записи не отображаются);
- права доступа к странице сотрудников и видимость пункта «Админ-панель»;
- действия «Заселить» и «Выселить» в админ-панели;
- пагинацию и фильтры списка номеров (по цене и по доступности на даты).

Запуск: `python manage.py test`. Результат: `Ran 25 tests … OK`.

![Результат выполнения тестов](img/h15_tests.png)

## 2.10. Соответствие требованиям

| Требование | Реализация |
|---|---|
| Django, паттерн MVC (MVT) | модели, представления, шаблоны, маршруты по приложениям |
| Шаблонизатор Jinja2 | второй движок шаблонов, `hotel_site/jinja2.py`, шаблоны в `hotels/jinja2/hotels/` |
| PostgreSQL | настройки `DATABASES`, драйвер `psycopg` |
| Регистрация пользователей | форма `RegisterForm`, автоматический вход |
| Просмотр и резервирование номеров | списки отелей и номеров, форма бронирования с проверками |
| Редактирование и удаление своих резервирований | «Мои бронирования», только свои и только статус «Забронирован» |
| Отзывы (период проживания, текст, рейтинг 1–10, комментатор) | модель `Review`, форма с валидацией |
| Заселение и выселение в Django-admin | действия «Заселить» / «Выселить» |
| Таблица постояльцев за последний месяц | страница «Постояльцы за месяц» |
| Для максимального балла: CSS | Bootstrap 5 |
| Для максимального балла: пагинация | отели, номера, отзывы, мои бронирования, постояльцы, все бронирования |
| Для максимального балла: фильтрация и поиск | поиск и фильтр отелей, многокритериальный фильтр номеров, фильтры в таблицах |
| Для максимального балла: разграничение прав | `is_staff` в шаблонах, `@login_required`, 403 для обычных пользователей |

## 2.11. Запуск проекта

```bash
# 1. PostgreSQL и база
brew install postgresql@16
brew services start postgresql@16
createdb hotels_db

# 2. Файл .env (образец — .env.example)

# 3. Окружение и зависимости
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. Миграции, демо-данные, запуск
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Демо-учётные записи: `admin` / `admin12345` (сотрудник), `ivan`, `anna`, `maria`, `john` / `guest12345`.

---

## Вывод

В ходе работы изучены основы фреймворка Django: создание проекта и приложений, модели и миграции, связи «один ко многим» и «многие ко многим» (в том числе через ассоциативную модель), админ-панель и её расширение действиями, представления на функциях и классах, формы, аутентификация и расширение модели пользователя через `AbstractUser`. На практике освоены PostgreSQL, шаблонизатор Jinja2 и его отличия от шаблонов Django, а также пагинация, фильтрация, поиск и разграничение прав доступа. Реализован сайт «Список отелей» с бронированием, отзывами, заселением и выселением через админ-панель и таблицей постояльцев за последний месяц; работа покрыта 25 автоматическими тестами.