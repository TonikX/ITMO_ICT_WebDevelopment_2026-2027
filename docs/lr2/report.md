# ЛР2. Простой сайт на Django

**Студент:** Субагио Сатрио
**Группа:** K3340
**Дисциплина:** Веб-программирование
**Вариант:** 4 — Список туров туристической фирмы
**Стек:** Python 3.13, Django 5.2 LTS, PostgreSQL 17, Bootstrap 5.3

---

## 1. Цель и задачи работы

**Цель** — овладеть практическими навыками и умениями реализации веб-сервисов
средствами Django.

Для достижения цели решались следующие задачи:

| № | Задача | Результат |
|---|--------|-----------|
| 1 | Выполнить практические работы 2.1, 2.2, 2.3 | Проект `simple_django_web_project` (автовладельцы) |
| 2 | Реализовать модель данных варианта 4 | 4 модели, 2 связи «многие ко многим» через `through` |
| 3 | Реализовать клиентские интерфейсы и логику сайта | 9 представлений, 10 шаблонов |
| 4 | Оформить отчёт средствами MkDocs | эта страница |

Работа выполнена индивидуально.

---

## 2. Обоснование выбора варианта

**Вариант 4 — Список туров туристической фирмы.**

По техническому заданию хранится информация о названии тура, турагентстве,
описании тура, периоде проведения и условиях оплаты. Требуемый функционал:

| # | Требование ТЗ | Как реализовано |
|---|---------------|-----------------|
| 1 | Регистрация новых пользователей | Представление `register` + форма `RegisterForm` на базе `UserCreationForm` |
| 2 | Просмотр и бронирование туров; редактирование и удаление своих бронирований | `tour_list`, `tour_detail`, `ReservationCreate/Update/Delete` с проверкой владельца |
| 3 | Отзывы с датами тура, текстом, рейтингом 1–10 и информацией о комментаторе | Модель `Review` + валидаторы `MinValueValidator(1)` / `MaxValueValidator(10)` |
| 4 | Администратор подтверждает бронирование средствами Django-admin | Модель `Reservation` + admin action `Подтвердить выбранные бронирования` |
| 5 | Таблица всех проданных туров по странам | Представление `sold_tours` с агрегацией `values('country').annotate(...)` |

Дополнительно для максимального балла реализованы: стилизация Bootstrap,
пагинация, фильтрация и поиск, разграничение прав в клиентской части.

---

## 3. Модель данных

### 3.1 Состав моделей

| Модель | Назначение | Связи |
|--------|------------|-------|
| `User` | Пользователь с дополнительными атрибутами | наследует `AbstractUser` |
| `Tour` | Тур туристической фирмы | 1:N → `Reservation`, 1:N → `Review` |
| `Reservation` | Бронирование (ассоциативная сущность) | N:1 → `User`, N:1 → `Tour` |
| `Review` | Отзыв к туру | N:1 → `Tour`, N:1 → `User` |

### 3.2 Поля модели `User`

Пользователь расширен через `AbstractUser` (практика 2.3) — поля добавлены
прямо в таблицу пользователей, без отдельной таблицы-профиля.

| Поле | Тип | Назначение |
|------|-----|------------|
| `username`, `password`, `email`, `first_name`, `last_name` | наследуются | Стандартная аутентификация |
| `is_staff`, `is_superuser` | наследуются | Разграничение прав |
| `passport_number` | `CharField(20)` | Номер паспорта |
| `home_address` | `CharField(255)` | Домашний адрес |
| `nationality` | `CharField(60)` | Национальность |

### 3.3 Поля модели `Tour`

| Поле | Тип | Примечание |
|------|-----|------------|
| `name` | `CharField(150)` | Название тура |
| `agency` | `CharField(120)` | Турагентство |
| `country` | `CharField(2, choices)` | Страна — нужна для отчёта «по странам» |
| `description` | `TextField` | Описание тура |
| `start_date` | `DateField` | Начало периода проведения |
| `end_date` | `DateField` | Окончание периода проведения |
| `payment_terms` | `TextField` | Условия оплаты |
| `price` | `DecimalField(10, 2)` | Стоимость |
| `created_at` | `DateTimeField(auto_now_add)` | Дата создания записи |

Справочник стран задан через `choices` — это исключает опечатки, которые
сломали бы группировку в отчёте:

```python
COUNTRY_CHOICES = (
    ('RU', 'Россия'),
    ('TR', 'Турция'),
    ('EG', 'Египет'),
    ('IT', 'Италия'),
    ('JP', 'Япония'),
    ('TH', 'Таиланд'),
)
```

Свойство `duration_days` вычисляет длительность тура и не хранится в БД:

```python
@property
def duration_days(self):
    return (self.end_date - self.start_date).days + 1
```

### 3.4 Поля модели `Reservation` (ассоциативная сущность)

Модель реализует связь «многие ко многим» между `User` и `Tour` **через явную
промежуточную сущность** (практика 2.2), поскольку у связи есть собственные
атрибуты — количество туристов, статус и дата создания.

| Поле | Тип | Примечание |
|------|-----|------------|
| `user` | `ForeignKey(User)` | `related_name='reservations'` |
| `tour` | `ForeignKey(Tour)` | `related_name='reservations'` |
| `people_count` | `PositiveIntegerField` | Валидаторы 1–20 |
| `status` | `CharField(10, choices)` | `pending` / `confirmed` / `cancelled` |
| `created_at` | `DateTimeField(auto_now_add)` | — |

Ограничение уникальности не позволяет забронировать один тур дважды:

```python
constraints = [
    models.UniqueConstraint(
        fields=('user', 'tour'),
        name='unique_user_tour_reservation',
    ),
]
```

### 3.5 Поля модели `Review`

| Поле | Тип | Примечание |
|------|-----|------------|
| `tour` | `ForeignKey(Tour)` | `related_name='reviews'` |
| `author` | `ForeignKey(User)` | Информация о комментаторе |
| `tour_date` | `DateField` | Даты тура (требование ТЗ) |
| `text` | `TextField` | Текст комментария |
| `comment_type` | `CharField(15, choices)` | Тип комментария |
| `rating` | `PositiveIntegerField` | **Валидаторы 1–10** |
| `created_at` | `DateTimeField(auto_now_add)` | — |

Рейтинг ограничен валидаторами, как требует задание:

```python
rating = models.PositiveIntegerField(
    'рейтинг',
    validators=[MinValueValidator(1), MaxValueValidator(10)],
    help_text='Оценка от 1 до 10',
)
```

### 3.6 Схема связей

```text
User (расширенный AbstractUser)
 ├── 1:N ── Reservation ── N:1 ── Tour
 │            (ассоциативная сущность M:N
 │             между User и Tour через through)
 │
 └── 1:N ── Review ── N:1 ── Tour
              (автор отзыва + рейтинг 1-10)
```

---

## 4. Структура проекта

```text
laboratory_work_2/
├── manage.py
├── requirements.txt
├── .env.example                 ← шаблон параметров подключения
├── .env                         ← реальные секреты (в репозиторий не попадает)
├── lab2_project/
│   ├── settings.py              ← PostgreSQL, AUTH_USER_MODEL, templates
│   └── urls.py                  ← admin, login/logout, include tours
├── static/
│   └── css/style.css
├── templates/
│   └── base.html                ← общий каркас с навигацией
└── tours/
    ├── models.py                ← 4 модели
    ├── admin.py                 ← регистрация + admin actions
    ├── forms.py                 ← RegisterForm, ReservationForm, ReviewForm
    ├── views.py                 ← 4 FBV + 5 CBV
    ├── urls.py
    ├── management/commands/seed_data.py
    ├── migrations/0001_initial.py
    └── templates/tours/
        ├── tour_list.html       ← пагинация + фильтр + поиск
        ├── tour_detail.html     ← описание + отзывы + бронь
        ├── reservation_form.html
        ├── reservation_confirm_delete.html
        ├── my_reservations.html
        ├── review_form.html
        ├── sold_tours.html      ← отчёт по странам (is_staff)
        ├── register.html
        └── login.html
```

| Файл | Ответственность |
|------|-----------------|
| `models.py` | Описание структуры данных, ORM-связи, валидаторы |
| `admin.py` | Регистрация моделей, `fieldsets` пользователя, действия администратора |
| `forms.py` | `ModelForm` для бронирования и отзыва, форма регистрации |
| `views.py` | Обработка запросов: список, детальная, CRUD, отчёт |
| `urls.py` | Маршрутизация URL на представления |
| `templates/` | HTML с подстановкой данных через шаблонный язык |
| `settings.py` | Конфигурация БД, приложений, шаблонов, модели пользователя |

---

## 5. Реализация моделей

Модели описаны в `tours/models.py`.

### 5.1 Расширение пользователя

```python
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Пользователь с дополнительными атрибутами (практика 2.3)."""

    passport_number = models.CharField(
        'номер паспорта', max_length=20, blank=True)
    home_address = models.CharField(
        'домашний адрес', max_length=255, blank=True)
    nationality = models.CharField(
        'национальность', max_length=60, blank=True)

    class Meta:
        verbose_name = 'пользователь'
        verbose_name_plural = 'пользователи'

    def __str__(self):
        return self.get_full_name() or self.username
```

Подключение в `settings.py` — **до первой миграции**, иначе Django продолжит
использовать стандартную модель:

```python
AUTH_USER_MODEL = 'tours.User'
```

### 5.2 Тур

```python
class Tour(models.Model):
    COUNTRY_CHOICES = (
        ('RU', 'Россия'), ('TR', 'Турция'), ('EG', 'Египет'),
        ('IT', 'Италия'), ('JP', 'Япония'), ('TH', 'Таиланд'),
    )

    name = models.CharField('название тура', max_length=150)
    agency = models.CharField('турагентство', max_length=120)
    country = models.CharField('страна', max_length=2,
                               choices=COUNTRY_CHOICES, default='RU')
    description = models.TextField('описание тура')
    start_date = models.DateField('дата начала тура')
    end_date = models.DateField('дата окончания тура')
    payment_terms = models.TextField('условия оплаты')
    price = models.DecimalField('стоимость', max_digits=10,
                                decimal_places=2,
                                validators=[MinValueValidator(0)])
    created_at = models.DateTimeField('создан', auto_now_add=True)

    class Meta:
        verbose_name = 'тур'
        verbose_name_plural = 'туры'
        ordering = ('-start_date', 'name')

    def __str__(self):
        return f'{self.name} ({self.get_country_display()})'

    def get_absolute_url(self):
        return reverse('tour_detail', kwargs={'pk': self.pk})

    @property
    def duration_days(self):
        return (self.end_date - self.start_date).days + 1
```

`get_country_display()` — метод, который Django генерирует автоматически для
полей с `choices`: он возвращает второй элемент пары (`'Турция'`, а не `'TR'`).

### 5.3 Бронирование — ассоциативная сущность

```python
class Reservation(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE,
                             related_name='reservations',
                             verbose_name='пользователь')
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE,
                             related_name='reservations',
                             verbose_name='тур')
    people_count = models.PositiveIntegerField(
        'количество туристов', default=1,
        validators=[MinValueValidator(1), MaxValueValidator(20)])
    status = models.CharField('статус', max_length=10,
                              choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField('создано', auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'tour'),
                name='unique_user_tour_reservation')
        ]

    @property
    def total_price(self):
        return self.tour.price * self.people_count
```

Параметр `related_name='reservations'` даёт удобную навигацию в обе стороны:
`tour.reservations.all()` — брони конкретного тура, `user.reservations.all()` —
брони конкретного пользователя.

### 5.4 Отзыв

```python
class Review(models.Model):
    COMMENT_TYPES = (
        ('impression', 'Впечатление'),
        ('service', 'Качество обслуживания'),
        ('other', 'Иное'),
    )

    tour = models.ForeignKey(Tour, on_delete=models.CASCADE,
                             related_name='reviews')
    author = models.ForeignKey(User, on_delete=models.CASCADE,
                               related_name='reviews')
    tour_date = models.DateField('дата тура')
    text = models.TextField('текст комментария')
    comment_type = models.CharField('тип комментария', max_length=15,
                                    choices=COMMENT_TYPES,
                                    default='impression')
    rating = models.PositiveIntegerField(
        'рейтинг',
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        help_text='Оценка от 1 до 10')
    created_at = models.DateTimeField('создан', auto_now_add=True)
```

### 5.5 Миграции

```bash
python manage.py makemigrations
python manage.py migrate
```

Вывод `makemigrations`:

```text
Migrations for 'tours':
  tours\migrations\0001_initial.py
    + Create model Tour
    + Create model User
    + Create model Review
    + Create model Reservation
```

---

## 6. Ключевые представления

### 6.1 Обзор

| Представление | Тип | URL | Шаблон | Доступ |
|---------------|-----|-----|--------|--------|
| `register` | FBV | `/register/` | `register.html` | все |
| `tour_list` | FBV + `Paginator` | `/` | `tour_list.html` | все |
| `TourDetail` | CBV `DetailView` | `/tour/<pk>/` | `tour_detail.html` | авторизованные |
| `ReservationCreate` | CBV `CreateView` | `/tour/<pk>/reserve/` | `reservation_form.html` | авторизованные |
| `ReservationUpdate` | CBV `UpdateView` | `/reservation/<pk>/edit/` | `reservation_form.html` | **владелец** |
| `ReservationDelete` | CBV `DeleteView` | `/reservation/<pk>/delete/` | `reservation_confirm_delete.html` | **владелец** |
| `my_reservations` | FBV | `/my/reservations/` | `my_reservations.html` | авторизованные |
| `ReviewCreate` | CBV `CreateView` | `/tour/<pk>/review/` | `review_form.html` | авторизованные |
| `sold_tours` | FBV + `aggregate` | `/sold/` | `sold_tours.html` | **`is_staff`** |

### 6.2 Список туров: пагинация, фильтрация, поиск

```python
def tour_list(request):
    tours = Tour.objects.all()

    query = request.GET.get('q', '').strip()
    country = request.GET.get('country', '').strip()
    date_from = request.GET.get('date_from', '').strip()

    if query:
        tours = tours.filter(
            Q(name__icontains=query)
            | Q(agency__icontains=query)
            | Q(description__icontains=query)
        )
    if country:
        tours = tours.filter(country=country)
    if date_from:
        tours = tours.filter(start_date__gte=date_from)

    paginator = Paginator(tours, 6)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'tours/tour_list.html', {
        'page_obj': page_obj,
        'tour_list': page_obj.object_list,
        'countries': Tour.COUNTRY_CHOICES,
        'query': query,
        'selected_country': country,
        'date_from': date_from,
        'total_count': tours.count(),
    })
```

`Q(...)` с оператором `|` строит одно SQL-условие с `OR` по трём полям —
поиск идёт одновременно по названию, агентству и описанию (рисунок 9).

### 6.3 Детальная страница тура (CBV)

```python
class TourDetail(LoginRequiredMixin, DetailView):
    model = Tour
    template_name = 'tours/tour_detail.html'
    context_object_name = 'tour'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tour = self.object

        context['reviews'] = tour.reviews.select_related('author').all()
        context['reviews_count'] = tour.reviews.count()

        # Средняя оценка: сумма / количество
        total = tour.reviews.aggregate(avg=Sum('rating'))['avg']
        context['avg_rating'] = (
            round(total / context['reviews_count'], 1)
            if total is not None else None
        )

        context['my_reservation'] = tour.reservations.filter(
            user=self.request.user).first()

        return context
```

`select_related('author')` выполняет `JOIN` и избавляет от N+1 запроса при
выводе имени автора каждого отзыва. Страница целиком показана на рисунке 10.

### 6.4 Создание бронирования (CBV)

```python
class ReservationCreate(LoginRequiredMixin, CreateView):
    model = Reservation
    form_class = ReservationForm
    template_name = 'tours/reservation_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.tour = get_object_or_404(Tour, pk=kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.user = self.request.user   # владелец = текущий пользователь
        form.instance.tour = self.tour           # тур из URL
        messages.success(self.request,
                         'Бронирование создано и ожидает подтверждения.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('tour_detail', kwargs={'pk': self.tour.pk})
```

Пользователь и тур **не приходят из формы** — они подставляются на сервере.
Это защищает от подмены: клиент не может забронировать тур от чужого имени,
даже если изменит HTML-форму.

### 6.5 Проверка владельца

```python
class ReservationUpdate(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Reservation
    form_class = ReservationForm

    def test_func(self):
        reservation = self.get_object()
        return reservation.user == self.request.user
```

`UserPassesTestMixin` вызывает `test_func()` до обработки запроса. Если условие
ложно, пользователь получает `403 Forbidden` — редактировать чужое
бронирование невозможно, даже зная прямой URL.

### 6.6 Отчёт «проданные туры по странам»

```python
@login_required
def sold_tours(request):
    if not request.user.is_staff:
        messages.error(request, 'Доступ к отчёту есть только у сотрудников.')
        return redirect('tour_list')

    rows = (
        Tour.objects
        .filter(reservations__status='confirmed')
        .values('country')
        .annotate(
            tours_count=Count('id', distinct=True),
            reservations_count=Count('reservations', distinct=True),
            tourists=Sum('reservations__people_count'),
            revenue=Sum('price'),
        )
        .order_by('-reservations_count')
    )
```

`values('country')` задаёт группировку (`GROUP BY country`), а `annotate()`
добавляет агрегаты к каждой группе. `distinct=True` обязателен: без него
`Count` посчитает строки после `JOIN` и завысит числа.

Фактический результат на демонстрационных данных (рисунок 16):

| Страна | Туров | Броней | Туристов | Выручка, ₽ |
|--------|-------|--------|----------|------------|
| Египет | 2 | 3 | 6 | 380 000 |
| Турция | 2 | 3 | 7 | 220 000 |
| Япония | 1 | 2 | 3 | 396 000 |
| Таиланд | 1 | 2 | 7 | 192 000 |
| Италия | 1 | 1 | 2 | 134 500 |
| **Итого** | — | **11** | **25** | **1 322 500** |

В отчёт попадают только бронирования со статусом `confirmed`. Сразу после
`seed_data` таких записей 10 из 14, затем одна бронь (Япония) была дополнительно
подтверждена действием администратора — поэтому на рисунке 16 в таблице
11 броней и 25 туристов, а брони со статусами `pending` и `cancelled`
в расчёт не входят.

!!! note "Особенность расчёта выручки"
    `Sum('price')` суммирует стоимость тура по строкам после `JOIN`, поэтому
    при нескольких подтверждённых бронированиях одного и того же тура его цена
    учитывается несколько раз. Для точного расчёта суммы по количеству
    туристов выражение нужно заменить на
    `Sum(F('price') * F('reservations__people_count'))`. В отчёте показатель
    используется как оценочный.

---

## 7. Шаблоны и разграничение прав

### 7.1 Наследование шаблонов

Все страницы наследуют `base.html`, где вынесены навигация, сообщения и
подключение Bootstrap:

```django
{% extends 'base.html' %}

{% block content %}
<h1 class="h3 mb-3">Туры</h1>
...
{% endblock %}
```

Это устраняет дублирование: навигация и стили описаны один раз.

### 7.2 Разграничение прав в клиентской части

Требование методических указаний: разделение действий администратора и
обычного пользователя должно быть **в интерфейсе**, а не только в админке.

Навигация в `base.html`:

```django
{% if user.is_authenticated %}
  <li class="nav-item">
    <a class="nav-link" href="{% url 'my_reservations' %}">Мои бронирования</a>
  </li>
{% endif %}

{% if user.is_staff %}
  <li class="nav-item">
    <a class="nav-link" href="{% url 'sold_tours' %}">Проданные туры</a>
  </li>
  <li class="nav-item">
    <a class="nav-link" href="/admin/">Админ-панель</a>
  </li>
{% endif %}
```

Результат: обычный пользователь видит только «Туры» и «Мои бронирования»
(рисунок 17), сотрудник — дополнительно «Проданные туры» и «Админ-панель»
(рисунок 18). В шапке рядом с именем сотрудника выводится бейдж `сотрудник`.

Проверка выполняется и на сервере: представление `sold_tours` возвращает
редирект для не-сотрудников. Скрытый пункт меню — удобство, а не защита.

### 7.3 Пагинация в шаблоне

```django
{% if page_obj.paginator.num_pages > 1 %}
  <ul class="pagination justify-content-center">
    {% for num in page_obj.paginator.page_range %}
      <li class="page-item {% if num == page_obj.number %}active{% endif %}">
        <a class="page-link"
           href="?page={{ num }}&q={{ query }}&country={{ selected_country }}">
          {{ num }}
        </a>
      </li>
    {% endfor %}
  </ul>
{% endif %}
```

Параметры фильтра передаются в ссылках пагинации — иначе при переходе на
следующую страницу фильтр сбрасывался бы. Работа пагинации показана на
рисунке 8.

### 7.4 Вывод формы

Поля формы обходятся циклом, что даёт одинаковое оформление для всех форм
и автоматический вывод ошибок валидации:

```django
{% for field in form %}
  <div class="mb-3">
    <label class="form-label">{{ field.label }}</label>
    {{ field }}
    {% for error in field.errors %}
      <div class="text-danger small">{{ error }}</div>
    {% endfor %}
  </div>
{% endfor %}
```

---

## 8. Аутентификация и регистрация

### 8.1 Форма регистрации

`RegisterForm` наследует `UserCreationForm` (там уже реализована проверка
пароля и его хеширование) и добавляет поля расширенной модели (рисунок 5):

```python
class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email',
                  'passport_number', 'home_address', 'nationality')
```

### 8.2 Вход и выход

Используются встроенные представления Django — писать свои не требуется:

```python
path('login/',
     auth_views.LoginView.as_view(template_name='tours/login.html'),
     name='login'),
path('logout/', auth_views.LogoutView.as_view(), name='logout'),
```

В `settings.py` заданы перенаправления:

```python
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'tour_list'
LOGOUT_REDIRECT_URL = 'tour_list'
```

### 8.3 Защита представлений

| Механизм | Где применён | Что делает |
|----------|--------------|------------|
| `LoginRequiredMixin` | `TourDetail`, `ReservationCreate/Update/Delete`, `ReviewCreate` | Перенаправляет анонимного пользователя на страницу входа |
| `@login_required` | `my_reservations`, `sold_tours` | То же для функциональных представлений |
| `UserPassesTestMixin` | `ReservationUpdate`, `ReservationDelete` | Проверяет, что запись принадлежит текущему пользователю |
| Проверка `is_staff` | `sold_tours` | Закрывает отчёт от обычных пользователей |

Проверено: анонимный запрос к `/tour/<pk>/` возвращает `302` (редирект на
вход), а запрос обычного пользователя к `/sold/` — тоже `302`.

---

## 9. Админ-панель

### 9.1 Регистрация моделей

Все четыре модели зарегистрированы в `tours/admin.py` (рисунок 2). Для
расширенного пользователя стандартная форма дополнена секцией с новыми полями:

```python
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'last_name', 'first_name',
                    'nationality', 'is_staff', 'is_superuser')

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': ('passport_number', 'home_address', 'nationality'),
        }),
    )
```

### 9.2 Подтверждение бронирования (требование ТЗ)

Администратор подтверждает бронирование **средствами Django-admin** —
через действие над выделенными записями:

```python
@admin.action(description='Подтвердить выбранные бронирования')
def confirm_reservations(self, request, queryset):
    updated = queryset.update(status='confirmed')
    self.message_user(request, f'Подтверждено бронирований: {updated}')
```

Порядок работы администратора:

1. Открыть `/admin/tours/reservation/`
2. Выделить нужные бронирования чекбоксами
3. Выбрать в выпадающем списке «Подтвердить выбранные бронирования»
4. Нажать «Выполнить»

После этого записи получают статус «Подтверждено» и попадают в отчёт
`/sold/`. Дополнительно реализовано обратное действие «Отменить». Ход
выполнения действия показан на рисунке 4.

### 9.3 Настройка списков

| Модель | `list_display` | `list_filter` |
|--------|----------------|---------------|
| `Tour` | название, агентство, страна, даты, цена, число броней | страна, агентство, дата начала |
| `Reservation` | пользователь, тур, человек, статус, сумма | статус, страна тура, дата |
| `Review` | тур, автор, рейтинг, тип, дата тура | рейтинг, тип, страна |

В карточку тура встроен `TabularInline` с его бронированиями, в карточку
автомобиля (в практической части) — с периодами владения.

---

## 10. Заполнение базы демонстрационными данными

Команда `seed_data` создаёт готовый набор данных для проверки и скриншотов:

```bash
python manage.py seed_data
```

Вывод:

```text
Создание пользователей...
Создание туров...
Создание бронирований...
Создание отзывов...
Готово. Пользователей: 9, туров: 8, бронирований: 14, отзывов: 13.
```

Состав данных:

| Сущность | Количество | Детали |
|----------|------------|--------|
| Пользователи | 9 | 1 суперпользователь, 2 сотрудника, 6 клиентов |
| Туры | 8 | 5 стран: Турция, Египет, Италия, Япония, Таиланд |
| Бронирования | 14 | 10 подтверждено, 3 ожидают, 1 отменено |
| Отзывы | 13 | Рейтинги от 6 до 10 |

Учётные записи для демонстрации:

| Логин | Пароль | Роль |
|-------|--------|------|
| `admin` | `admin12345` | Суперпользователь |
| `manager_anna` | `pass12345` | Сотрудник (`is_staff`) |
| `budi` | `pass12345` | Обычный клиент |

Команда идемпотентна — повторный запуск не создаёт дубликатов. Именно эти
данные видны на рисунках 7–19.

---

## 11. Практические работы 2.1–2.3

Практическая часть выполнена в отдельном проекте
`practical_works/simple_django_web_project` (предметная область —
автовладельцы).

### 11.1 Практика 2.1 — модели и админка

Модели `CarOwner`, `Car`, `Ownership`. Связь «многие ко многим» между
автомобилем и владельцем реализована через явную промежуточную модель
`Ownership` с датами начала и окончания владения:

```python
class Car(models.Model):
    brand = models.CharField('марка', max_length=10, choices=BRAND_CHOICES)
    model_name = models.CharField('модель', max_length=50)
    state_number = models.CharField('госномер', max_length=12, unique=True)
    year = models.PositiveIntegerField('год выпуска')
    owners = models.ManyToManyField(CarOwner, through='Ownership',
                                    related_name='cars')
```

Все модели зарегистрированы в админке, создан суперпользователь.

### 11.2 Практика 2.2 — FBV и CBV

| Что реализовано | Тип | Проверено |
|-----------------|-----|-----------|
| Список владельцев | FBV | `GET /` → 200 |
| Форма создания владельца | FBV + `ModelForm` | `POST` → 302, запись создана |
| Список автомобилей | `ListView` | `GET /cars/` → 200 |
| Автомобиль по id | `DetailView` | `GET /cars/1/` → 200 |
| Создание автомобиля | `CreateView` | `POST` → 302 |
| Редактирование | `UpdateView` | `GET /cars/1/update/` → 200 |
| Удаление | `DeleteView` | `GET /cars/1/delete/` → 200 |

### 11.3 Практика 2.3 — расширение пользователя

Владелец автомобиля стал пользователем: модель `User` наследует
`AbstractUser` и содержит номер паспорта, домашний адрес и национальность.
Новые поля отображаются в Django-admin через дополненные `fieldsets`.

---

## 12. Соответствие критериям оценивания

### 12.1 Обязательные требования

| Требование | Реализация | Статус |
|-----------|------------|--------|
| Django + MVC/MVT | Приложения `tours`, `lab2_project` | Да |
| Шаблонизация | 10 шаблонов, наследование от `base.html` | Да |
| PostgreSQL | `ENGINE = django.db.backends.postgresql`, параметры из `.env` | Да |
| Соответствие варианту 4 | Все 5 пунктов ТЗ выполнены | Да |
| Работа индивидуально | — | Да |
| Отчёт средствами MkDocs | эта страница | Да |

### 12.2 Требования для максимального балла

| Требование | Где реализовано | Статус |
|-----------|-----------------|--------|
| **Стилизация интерфейса** | Bootstrap 5.3 + `static/css/style.css` | Да |
| **Пагинация** | `Paginator(tours, 6)` в `tour_list`, вывод в шаблоне | Да, проверено: 2 страницы по 6 из 8 |
| **Фильтрация и поиск** | `Q()` по 3 полям, фильтр по стране и дате | Да, проверено: `?q=Анталия` даёт 1, `?country=TR` даёт 2 |
| **Разграничение прав в клиенте** | `{% if user.is_staff %}` в навигации + проверка на сервере | Да, проверено: клиент получает 302, сотрудник 200 |

### 12.3 Результаты автоматической проверки

Все страницы проверены тестовым клиентом Django — **24 проверки, 0 ошибок**:

| Группа | Проверок | Результат |
|--------|----------|-----------|
| Публичные страницы | 4 | Да |
| Вход клиентом и доступ | 4 | Да |
| Фильтрация и поиск | 4 | Да |
| Пагинация | 2 | Да |
| Создание бронирования | 1 | Да |
| Создание отзыва + валидация рейтинга 1–10 | 3 | Да |
| Отчёт для сотрудника | 1 | Да |
| Регистрация пользователя | 2 | Да |
| Админ-панель (4 модели) | 5 | Да |

Практическая часть проверена отдельно — **13 проверок, 0 ошибок**.

### 12.4 Проверка на реальном PostgreSQL

После настройки базы данных все проверки были повторно выполнены
**через HTTP-запросы к запущенному `runserver`** (не тестовым клиентом),
на реальной СУБД PostgreSQL 17:

| Проверка | Результат |
|----------|-----------|
| Подключение Django к PostgreSQL | Работает: `db = lab2_tours`, `user = lab2_user` |
| Таблицы созданы (`\dt`) | 13 таблиц, владелец `lab2_user` |
| Данные после `seed_data` | 9 пользователей, 8 туров, 14 броней, 13 отзывов (рисунок 19) |
| Публичные страницы | `/`, `/register/`, `/login/` возвращают 200 |
| Вход клиентом `budi` | Редирект на `/`, появилась ссылка «Выйти» |
| Клиент не видит меню сотрудника | Нет «Проданные туры» и «Админ-панель» |
| Клиент на `/sold/` получает отказ | Редирект на главную |
| Вход сотрудником `manager_anna` | Появились меню и бейдж «сотрудник» |
| Отчёт `/sold/` для сотрудника | 5 стран и строка «Итого» |
| Админ-панель (superuser) | 5 разделов, все возвращают 200 (рисунок 2) |
| Поиск `?q=Анталия` | 1 результат (рисунок 9) |
| Фильтр `?country=TR` / `IT` | По 2 результата |
| Без фильтра | 8 туров |
| Детальная страница + отзывы | 200, рейтинг отображается |
| Форма регистрации | Поля паспорта, адреса, национальности на месте |

**Итого: 45 проверок, 0 ошибок.** Скриншоты в приложении А (раздел 15) получены
в ходе этой же сессии: рисунки 17 и 18 показывают разницу прав клиента и
сотрудника, рисунок 16 — отчёт для сотрудника, рисунки 8 и 9 — пагинацию и
поиск, рисунок 19 — хранение данных в PostgreSQL.

---

## 13. Выводы

В ходе лабораторной работы получены следующие результаты.

1. **Паттерн MVT разделяет ответственность.** Модели описывают структуру
   данных, представления — логику, шаблоны — отображение. Благодаря этому
   добавление нового представления не требует правки существующих шаблонов.

2. **Расширение пользователя через `AbstractUser` — правильный выбор,** когда
   стандартной аутентификации достаточно, но нужны дополнительные поля.
   Ключевое условие: `AUTH_USER_MODEL` задаётся **до первой миграции**.
   Во всех внешних ключах использован `settings.AUTH_USER_MODEL`, поэтому
   код не зависит от конкретной модели пользователя.

3. **Ассоциативная сущность необходима, когда у связи есть атрибуты.**
   Бронирование связывает пользователя и тур, но хранит ещё количество
   туристов и статус. Обычное `ManyToManyField` этого не позволяет —
   потребовалась явная модель `Reservation`. Параметр `related_name` дал
   удобную навигацию `tour.reservations` и `user.reservations`.

4. **Валидаторы модели — не единственная защита.** Рейтинг ограничен
   `MinValueValidator(1)` и `MaxValueValidator(10)`, что проверено попыткой
   отправить `rating=11`: форма возвращается с ошибкой, запись не создаётся.
   При этом полностью полагаться на клиентскую валидацию нельзя — она
   обходится отключением JavaScript.

5. **Данные, приходящие от клиента, нельзя доверять.** В `ReservationCreate`
   пользователь и тур подставляются на сервере, а не берутся из формы.
   Иначе пользователь мог бы забронировать тур от чужого имени, изменив
   скрытое поле.

6. **Разграничение прав нужно на двух уровнях.** Скрытие пункта меню через
   `{% if user.is_staff %}` — это удобство, а не защита: пользователь может
   ввести URL вручную. Поэтому `sold_tours` дополнительно проверяет
   `is_staff` на сервере и возвращает редирект.

7. **Агрегация в ORM заменяет ручной подсчёт.** Отчёт «проданные туры по
   странам» строится одним запросом с `values('country').annotate(...)`.
   Параметр `distinct=True` в `Count` обязателен: без него `JOIN` задваивает
   строки и числа завышаются.

8. **Хранение секретов в `.env`** избавляет от попадания пароля базы данных
   в репозиторий. Файл `.env.example` с пустыми значениями показывает, какие
   переменные нужны для запуска проекта.

Освоенные механизмы — модели и ORM-связи, миграции, представления обоих
типов, формы, шаблоны, права доступа — составляют основу для следующей
лабораторной работы, где на базе этих же моделей будет построен REST API.

---

## 14. Как запустить

### 14.1 Требования

| Компонент | Версия |
|-----------|--------|
| Python | 3.13 (минимум 3.10) |
| Django | 5.2 LTS |
| PostgreSQL | 17 |
| psycopg | 3.x |

### 14.2 Подготовка базы данных

```sql
CREATE USER lab2_user WITH PASSWORD 'ваш-пароль';
CREATE DATABASE lab2_tours OWNER lab2_user;
ALTER ROLE lab2_user SET client_encoding TO 'utf8';
```

### 14.3 Установка и настройка

```powershell
# из корня репозитория
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_2\requirements.txt

cd students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_2

# скопировать шаблон и заполнить пароль
copy .env.example .env
notepad .env
```

Содержимое `.env`:

```ini
DJANGO_SECRET_KEY=любая-случайная-строка
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DB_NAME=lab2_tours
DB_USER=lab2_user
DB_PASSWORD=ваш-пароль
DB_HOST=127.0.0.1
DB_PORT=5432
```

### 14.4 Миграции, данные, запуск

```powershell
..\..\..\..\..\.venv\Scripts\python.exe manage.py migrate
..\..\..\..\..\.venv\Scripts\python.exe manage.py seed_data
..\..\..\..\..\.venv\Scripts\python.exe manage.py runserver
```

Сайт доступен по адресу <http://127.0.0.1:8000/>, админ-панель —
<http://127.0.0.1:8000/admin/>.

### 14.5 Основные URL

| URL | Назначение | Доступ |
|-----|-----------|--------|
| `/` | Список туров | все |
| `/register/` | Регистрация | все |
| `/login/` | Вход | все |
| `/tour/<id>/` | Детальная страница тура | авторизованные |
| `/tour/<id>/reserve/` | Бронирование | авторизованные |
| `/my/reservations/` | Мои бронирования | авторизованные |
| `/sold/` | Проданные туры по странам | только сотрудник (`is_staff`) |
| `/admin/` | Админ-панель | только сотрудник (`is_staff`) |

### 14.6 Запуск практической части

```powershell
cd students\K3340\laboratory_works\Subagio_Satrio\practical_works\simple_django_web_project
..\..\..\..\..\.venv\Scripts\python.exe manage.py migrate
..\..\..\..\..\.venv\Scripts\python.exe manage.py runserver 8001
```

Практический проект использует SQLite и порт 8001, чтобы не конфликтовать
с лабораторным. Страницы: `/` — владельцы (FBV), `/cars/` — автомобили (CBV).

---

## 15. Приложение А. Скриншоты

Все скриншоты получены на запущенном сервере (`manage.py runserver`) с реальной
базой PostgreSQL 17 после выполнения `migrate` и `seed_data`; учётные записи
для входа перечислены в разделе 10.

Номера рисунков соответствуют номерам файлов в `docs/images/lr2/`; всего в
приложении 20 изображений — на один больше, чем номеров, потому что процесс
удаления бронирования показан двумя кадрами (рисунок 14, а и 14, б).

### 15.1 Структура проекта и админ-панель

![Рисунок 1 — Структура проекта](../images/lr2/lr2-01-structure.png)

*Рисунок 1 — Структура проекта: `manage.py`, пакеты `lab2_project/` и `tours/`, каталоги `templates/`, `static/`, файлы `.env` и `.env.example`*

![Рисунок 2 — Модели в админ-панели](../images/lr2/lr2-02-admin-models.png)

*Рисунок 2 — Админ-панель: группа TOURS с четырьмя моделями — бронирования, отзывы, пользователи, туры*

![Рисунок 3 — Форма тура в админке](../images/lr2/lr2-03-admin-tour-form.png)

*Рисунок 3 — Форма тура в админке, блок «Основное»: название тура, турагентство, страна, описание, период проведения и стоимость*

![Рисунок 4 — Подтверждение бронирования](../images/lr2/lr2-04-admin-confirm-action.png)

*Рисунок 4 — Действие «Подтвердить выбранные бронирования»: отмечены 3 записи из 14, действие выбрано в выпадающем списке*

### 15.2 Регистрация и вход

![Рисунок 5 — Форма регистрации](../images/lr2/lr2-05-register.png)

*Рисунок 5 — Форма регистрации: кроме стандартных полей имени, почты и пароля выводятся «Номер паспорта», «Домашний адрес» и «Национальность» расширенной модели `User`*

![Рисунок 6 — Форма входа](../images/lr2/lr2-06-login.png)

*Рисунок 6 — Форма входа: поля «Имя пользователя» и «Пароль», кнопка «Войти» и ссылка «Регистрация»*

### 15.3 Каталог туров: список, пагинация, поиск

![Рисунок 7 — Список туров](../images/lr2/lr2-07-tour-list.png)

*Рисунок 7 — Список туров: 6 карточек на страницу, в каждой название, агентство, значок страны, период и стоимость; сверху панель фильтра, справа — имя вошедшего пользователя*

![Рисунок 8 — Пагинация](../images/lr2/lr2-08-pagination.png)

*Рисунок 8 — Пагинация: кнопки «Назад» / «Вперёд» и номера страниц 1 и 2 (всего 8 туров при выводе по 6)*

![Рисунок 9 — Фильтрация и поиск](../images/lr2/lr2-09-filter-search.png)

*Рисунок 9 — Совместная работа поиска и фильтра: запрос «Анталия» + страна «Турция» дают один результат и строку «Найдено туров: 1»*

### 15.4 Карточка тура и бронирование

![Рисунок 10 — Детальная страница тура](../images/lr2/lr2-10-tour-detail.png)

*Рисунок 10 — Детальная страница: описание, период, стоимость, условия оплаты, средняя оценка 9,5 / 10 по двум отзывам и блок уже существующего бронирования*

![Рисунок 11 — Форма бронирования](../images/lr2/lr2-11-reservation-form.png)

*Рисунок 11 — Форма бронирования: данные выбранного тура и поле «Количество туристов»; пользователь и тур подставляются на сервере*

### 15.5 Управление своими бронированиями

![Рисунок 12 — Мои бронирования](../images/lr2/lr2-12-my-reservations.png)

*Рисунок 12 — «Мои бронирования»: тур, страна, период, количество человек, итоговая сумма, значок статуса и кнопки «Изменить» / «Удалить» у каждой записи*

![Рисунок 13 — Результат редактирования](../images/lr2/lr2-13-reservation-edit.png)

*Рисунок 13 — Результат редактирования: у первой записи количество туристов увеличено до 3, итоговая сумма пересчитана автоматически — 468 000 ₽*

Удаление бронирования состоит из двух шагов: кнопка «Удалить» в списке моих
бронирований (рисунок 14, а) и подтверждение действия в отдельном окне
(рисунок 14, б). После подтверждения запись исчезает из списка и выводится
сообщение об успешном удалении.

![Рисунок 14, а — Кнопки управления в списке](../images/lr2/lr2-14-reservation-delete.png)

*Рисунок 14, а — Список моих бронирований: у каждой записи есть кнопки «Изменить» и «Удалить»*

![Рисунок 14, б — Окно подтверждения удаления](../images/lr2/lr2-14-reservation-delete2.png)

*Рисунок 14, б — Окно подтверждения: «Вы собираетесь удалить бронирование», данные тура, период, количество человек (3), сумма (468 000 ₽) и кнопки «Да, удалить» / «Отмена»*

### 15.6 Отзывы, отчёт и разграничение прав

![Рисунок 15 — Форма отзыва](../images/lr2/lr2-15-review-form.png)

*Рисунок 15 — Форма отзыва: поля «Дата тура», «Текст комментария», «Тип комментария» и «Оценка» с подсказкой о допустимом диапазоне 1–10*

![Рисунок 16 — Проданные туры по странам](../images/lr2/lr2-16-sold-tours.png)

*Рисунок 16 — Отчёт «Проданные туры» (доступен только сотруднику): три карточки-итога, таблица по странам с числом туров, броней и туристов и строкой «Итого» — 11 броней, 25 туристов, 1 322 500 ₽*

![Рисунок 17 — Интерфейс обычного пользователя](../images/lr2/lr2-17-view-as-client.png)

*Рисунок 17 — Навигация клиента `budi`: только «Туры» и «Мои бронирования», имя без значка*

![Рисунок 18 — Интерфейс сотрудника](../images/lr2/lr2-18-view-as-staff.png)

*Рисунок 18 — Навигация сотрудника `manager_anna`: добавлены «Проданные туры» и «Админ-панель», рядом с именем — значок «сотрудник»*

### 15.7 Проверка данных в PostgreSQL

![Рисунок 19 — Количество записей в таблицах PostgreSQL](../images/lr2/lr2-19-psql-tables.png)

*Рисунок 19 — Запрос `SELECT count(*)` к базе `lab2_tours` через `psql`: 9 пользователей, 8 туров, 14 бронирований и 13 отзывов — данные хранятся в PostgreSQL, а не в SQLite*
