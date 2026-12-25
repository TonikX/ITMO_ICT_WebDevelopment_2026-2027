# Лабораторная работа 2
## Практика 2.1

### Задание 1
С помощью джанго создабю проект и инициализирую в нем приложение
![alt text](image.png)
![alt text](image-1.png)

### Задание 2
Создаю в фалйе ```models.py``` таблицы по тз и применяю миграции

```python
from django.db import models

class CarOwner(models.Model):
    last_name = models.CharField(max_length=30)
    first_name = models.CharField(max_length=30)
    birthday = models.DateTimeField(null=True)

class DriverLicense(models.Model):
    car_owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE)
    number = models.CharField(max_length=10)
    type = models.CharField(max_length=10)
    date_release = models.DateTimeField()

class Car(models.Model):
    license_plate = models.CharField(max_length=15)
    mark = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30)

class Ownership(models.Model):
    car_owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE)
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    date_start = models.DateTimeField()
    date_end = models.DateTimeField(null=True)
```

![alt text](image-2.png)

### Задание 3
Регистрирую модели
```python
from django.contrib import admin
from .models import Car, CarOwner, DriverLicense, Ownership

admin.site.register(Car)
admin.site.register(CarOwner)
admin.site.register(DriverLicense)
admin.site.register(Ownership)
```

Создаю суперюзера и запускаю сервер
![alt text](image-3.png)

Вхожу в аккаунт
![alt text](image-4.png)

![alt text](image-5.png)

![alt text](image-6.png)

![alt text](image-7.png)

### Задание 4

```python
from django.shortcuts import render, get_object_or_404
from .models import CarOwner

# Create your views here.
def get_owner_by_id(request, owner_id):
    owner = get_object_or_404(CarOwner, pk=owner_id)  
    return render(request, 'owner.html', {'owner': owner})
```

### Задание 5

![alt text](image-8.png)

## Практика 2.2
### Задание 1
Создаю дополнительую таблицу которая будет связывать владельца и автомобиль
![alt text]({E991EE5A-880F-42B7-98A8-76066FFCFDA3}.png)

### Задание 2

Для задания создаю html страницы для каждого view

![alt text]({6B8BE18B-D6F8-4DD3-9754-3ACC6EAFE0AB}.png)

После чего пишу сами views и подключаю их к urls
![alt text]({C37116A2-C4E5-46F2-A9B3-978DCF43A918}.png)
![alt text]({09682574-1F8F-4D7F-87BC-EDE19A21DA38}.png)

### Задание 3
Создаю форму, контроллеры и шаблоны

![alt text]({DF9FAADA-4B56-4B7D-9E76-09FDB5409444}.png)
![alt text]({274AAB65-8E70-41DA-BC17-5A819ADC8135}.png)
![alt text]({AA93A737-2B72-4E8E-B018-3FA0E267C3B7}.png)
![alt text]({68655432-14FA-4A16-A7A3-3459F68BB464}.png)

## Практика 2.3
Изменена модель пользовотеля

![alt text]({E285E69C-5E14-4D25-96E6-D29DE48551C7}.png)

В админке также добавлено отображение новых полей

![alt text]({5CE5697F-D8D4-4B8F-A38E-FAA16F7692F8}.png)

Также создана новая форма для создания пользователя

![alt text]({96F5FB6D-285B-498D-8B44-93D7F7477116}.png)

## Задание
Вариант 1 — Список отелей
По варианту требуется реализовать сайт сети отелей с регистрацией пользователей, просмотром и резервированием номеров (с редактированием/удалением своих броней), отзывами к номерам, заселением/выселением гостей администратором средствами Django‑admin и клиентской таблицей постояльцев за последний месяц. Дополнительно для максимального балла: стилизация (Tailwind CSS), пагинация, фильтрация/поиск и разграничение прав is_staff непосредственно в клиентском интерфейсе.

### 1. Настройка окружения: PostgreSQL и Jinja2
ТЗ требует СУБД PostgreSQL и шаблонизатор Jinja2. В `settings.py` подключил PostgreSQL:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'hotel_db',
        'USER': 'postgres',
        'PASSWORD': 'admin',
        'HOST': '127.0.0.1',
        'PORT': '5432',
    }
}
```
Jinja2 подключается через отдельный `TEMPLATES`‑backend. Именно благодаря этому в views.py можно рендерить шаблоны с `using='jinja2'`:
```python
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.jinja2.Jinja2',
        'DIRS': [BASE_DIR / 'core' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'environment': 'core.jinja2.environment',
            'extensions': [
                'jinja2.ext.i18n',
                'jinja2.ext.loopcontrols',
            ],
            'autoescape': True,
        },
    },
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]
```
```python
def environment(**options):
    env = Environment(**options)
    env.globals.update({
        'static': static,
        'url': lambda name, *args, **kwargs: reverse(name, args=args, kwargs=kwargs),
    })
    return env
```

### 2. Модель данных
```python
from django.db import models
from django.contrib.auth.models import User

class Amenity(models.Model):
    name = models.CharField(max_length=100, verbose_name="Удобство")
    
    def __str__(self):
        return self.name

class Hotel(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название отеля")
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='owned_hotels', verbose_name="Владелец")
    address = models.CharField(max_length=300, verbose_name="Адрес")
    description = models.TextField(verbose_name="Описание")

    def __str__(self):
        return self.name

class Room(models.Model):
    ROOM_TYPES = [('STD', 'Стандарт'), ('LUX', 'Люкс'), ('FAM', 'Семейный')]
    
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='rooms')
    room_type = models.CharField(max_length=3, choices=ROOM_TYPES, verbose_name="Тип номера")
    cost_per_night = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Стоимость/ночь")
    capacity = models.IntegerField(verbose_name="Вместимость")
    amenities = models.ManyToManyField(Amenity, blank=True, verbose_name="Удобства")

    def __str__(self):
        return f"{self.hotel.name} - {self.get_room_type_display()}"

class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('checked_in', 'Заселен'),
        ('checked_out', 'Выселен'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    check_in = models.DateField(verbose_name="Дата заезда")
    check_out = models.DateField(verbose_name="Дата выезда")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} -> {self.room} ({self.check_in} - {self.check_out})"

class Review(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    stay_check_in = models.DateField(verbose_name="Период проживания (заезд)")
    stay_check_out = models.DateField(verbose_name="Период проживания (выезд)")
    text = models.TextField(verbose_name="Текст отзыва")
    rating = models.IntegerField(choices=[(i, str(i)) for i in range(1, 11)], verbose_name="Рейтинг")

    def __str__(self):
        return f"Отзыв от {self.user.username} ({self.rating}/10)"
```

### 3. Регистрация и авторизация
Регистрация — через кастомную форму UserRegisterForm (с полем email и стилями Tailwind). Вход/выход — стандартные LoginView и собственный logout_view.

```python
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
```

```python
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Аккаунт {user.username} создан!')
            login(request, user)
            return redirect('hotel_list')
    else:
        form = UserRegisterForm()
    return render(request, 'core/register.html', {'form': form}, using='jinja2')

def logout_view(request):
    logout(request)
    return redirect('hotel_list')
```

Маршруты:
```python
path('register/', views.register, name='register'),
path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
path('logout/', views.logout_view, name='logout'),
```

### 4. Просмотр отелей и номеров, поиск и пагинация
Список отелей с поиском по названию/адресу и пагинацией (по 6 карточек). Детальная страница отеля — с фильтром номеров по типу и выводом отзывов.

```python
def hotel_list(request):
    query = request.GET.get('q', '')
    hotels = Hotel.objects.all()
    if query:
        hotels = hotels.filter(name__icontains=query) | hotels.filter(address__icontains=query)
    paginator = Paginator(hotels, 6)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'core/hotel_list.html', {'page_obj': page_obj, 'query': query}, using='jinja2')

def hotel_detail(request, hotel_id):
    hotel = get_object_or_404(Hotel, id=hotel_id)
    rooms = hotel.rooms.all()
    reviews = Review.objects.filter(room__hotel=hotel).select_related('user', 'room')
    room_type = request.GET.get('type', '')
    if room_type:
        rooms = rooms.filter(room_type=room_type)
    return render(request, 'core/hotel_detail.html',
                  {'hotel': hotel, 'rooms': rooms, 'reviews': reviews, 'room_type': room_type}, using='jinja2')
```

```py
path('', views.hotel_list, name='hotel_list'),
path('hotel/<int:hotel_id>/', views.hotel_detail, name='hotel_detail'),
```

### 5. Резервирование номеров (создание / редактирование / удаление)
Пользователь может создать бронь на номер, а также редактировать и удалять только свои бронирования — это обеспечено фильтром user=request.user в get_object_or_404.

```py
@login_required
def create_booking(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.room = room
            booking.save()
            messages.success(request, 'Бронь создана!')
            return redirect('my_bookings')
    else:
        form = BookingForm()
    return render(request, 'core/booking_form.html', {'form': form, 'room': room}, using='jinja2')

@login_required
def edit_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if request.method == 'POST':
        form = BookingForm(request.POST, instance=booking)
        if form.is_valid():
            form.save()
            messages.success(request, 'Бронь обновлена!')
            return redirect('my_bookings')
    else:
        form = BookingForm(instance=booking)
    return render(request, 'core/booking_form.html', {'form': form, 'room': booking.room, 'booking': booking}, using='jinja2')

@login_required
def delete_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if request.method == 'POST':
        booking.delete()
        messages.success(request, 'Бронь удалена.')
    return redirect('my_bookings')
```

```py
path('my-bookings/', views.my_bookings, name='my_bookings'),
path('booking/<int:room_id>/', views.create_booking, name='create_booking'),
path('booking/edit/<int:booking_id>/', views.edit_booking, name='edit_booking'),
path('booking/delete/<int:booking_id>/', views.delete_booking, name='delete_booking'),
```

### 6. Отзывы к номерам с автозаполнением периода проживания
При добавлении отзыва сохраняются период проживания, текст, рейтинг (1–10) и автор (request.user). Чтобы не заставлять пользователя вводить даты руками, период подтягивается из его бронирования этого номера: если бронь одна — даты проставляются автоматически и поля становятся readonly; если броней несколько — предлагается выбрать; если броней нет — поля заполняются вручную. Чужую бронь через ?booking_id= подставить нельзя (фильтр по user=request.user).

```py
@login_required
def add_review(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    user_bookings = Booking.objects.filter(user=request.user, room=room).order_by('-check_in')
    selected_booking = None
    booking_id = request.GET.get('booking_id')
    if booking_id:
        selected_booking = get_object_or_404(Booking, id=booking_id, user=request.user, room=room)
    elif user_bookings.count() == 1:
        selected_booking = user_bookings.first()
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.room = room
            review.save()
            messages.success(request, 'Отзыв добавлен!')
            return redirect('hotel_detail', hotel_id=room.hotel.id)
    else:
        initial = {}
        if selected_booking:
            initial = {'stay_check_in': selected_booking.check_in,
                       'stay_check_out': selected_booking.check_out}
        form = ReviewForm(initial=initial)
        if selected_booking:
            form.fields['stay_check_in'].widget.attrs['readonly'] = True
            form.fields['stay_check_out'].widget.attrs['readonly'] = True
    return render(request, 'core/review_form.html',
                  {'form': form, 'room': room, 'user_bookings': user_bookings, 'selected_booking': selected_booking}, using='jinja2')
```

### 7. Заселение и выселение гостя администратором
Администратор заселяет/выселяет гостя переключением status брони — и через Django‑admin (кастомные actions), и через клиентскую панель (см. п. 8).

```py
@admin.action(description='Заселить выбранных гостей')
def check_in_guests(modeladmin, request, queryset):
    queryset.update(status='checked_in')

@admin.action(description='Выселить выбранных гостей')
def check_out_guests(modeladmin, request, queryset):
    queryset.update(status='checked_out')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['user', 'room', 'check_in', 'check_out', 'status']
    list_filter = ['status']
    actions = [check_in_guests, check_out_guests]
```

### 8. Таблица постояльцев за последний месяц (клиентская часть)
Отдельная страница /admin-panel/guests/ доступна только is_staff. Формирует таблицу бронирований за последние 30 дней, с фильтром по отелю, пагинацией (по 20) и кнопками заселения/выселения прямо в таблице.

```py
@login_required
def recent_guests(request):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещен.')
        return redirect('hotel_list')
    one_month_ago = timezone.now().date() - timedelta(days=30)
    bookings = (Booking.objects.filter(check_in__gte=one_month_ago)
                .select_related('user', 'room__hotel').order_by('-check_in'))
    hotel_id = request.GET.get('hotel_id')
    hotels = Hotel.objects.all()
    if hotel_id:
        bookings = bookings.filter(room__hotel_id=hotel_id)
    paginator = Paginator(bookings, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'core/recent_guests.html',
                  {'page_obj': page_obj, 'hotels': hotels, 'hotel_id': hotel_id}, using='jinja2')

@login_required
def change_booking_status(request, booking_id):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещен.')
        return redirect('hotel_list')
    booking = get_object_or_404(Booking, id=booking_id)
    if booking.status == 'pending':
        booking.status = 'checked_in'; status_text = 'заселен'
    elif booking.status == 'checked_in':
        booking.status = 'checked_out'; status_text = 'выселен'
    else:
        booking.status = 'pending'; status_text = 'возвращен в ожидание'
    booking.save()
    messages.success(request, f'Гость {booking.user.username} {status_text}.')
    return redirect('recent_guests')
```

```py
path('admin-panel/guests/', views.recent_guests, name='recent_guests'),
path('booking/status/<int:booking_id>/', views.change_booking_status, name='change_booking_status'),
```

### 9. Разграничение прав в клиентском интерфейсе
сылка на админ‑панель и кнопки управления статусами видны только при request.user.is_staff — проверка выполняется в шаблоне, а не только через Django‑admin.

```py
{% if request.user.is_staff %}
    <a href="{{ url('recent_guests') }}" class="bg-yellow-500 px-2 py-1 rounded hover:bg-yellow-600">Панель админа</a>
{% endif %}
```

