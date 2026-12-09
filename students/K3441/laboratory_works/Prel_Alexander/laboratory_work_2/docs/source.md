# Исходный код ЛР2

Прель Александр · К3441

## django_project_prel/__init__.py

```python

```

## django_project_prel/jinja2.py

```python
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from datetime import datetime
from jinja2 import Environment


def environment(**options):
    env = Environment(**options)

    def page_link(request, page):
        params = request.GET.copy()
        params["page"] = page
        return "?" + params.urlencode()

    env.globals.update(static=static, url=reverse, page_link=page_link)

    def date_ru(value):
        if not value:
            return "—"
        if isinstance(value, datetime):
            return timezone.localtime(value).strftime("%d.%m.%Y %H:%M")
        return value.strftime("%d.%m.%Y")

    env.filters["date_ru"] = date_ru
    return env
```

## django_project_prel/settings.py

```python
"""Локальная ЛР2: PostgreSQL, Jinja2 для сайта, DTL для штатного Django Admin."""

import json
import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
WORKSPACE = BASE_DIR
CONFIG_FILE = WORKSPACE / ".local/lr2/config.json"
local = json.loads(CONFIG_FILE.read_text()) if CONFIG_FILE.exists() else {}
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", local.get("secret_key", ""))
if not SECRET_KEY:
    raise ImproperlyConfigured("Выполните python3 tools/lr2.py setup из корня проекта")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "testserver"]
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "project_first_app",
    "hotels",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "django_project_prel.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.jinja2.Jinja2",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "environment": "django_project_prel.jinja2.environment",
            "context_processors": [
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    },
]
WSGI_APPLICATION = "django_project_prel.wsgi.application"
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("PGDATABASE", "prel_lr2"),
        "USER": os.environ.get("PGUSER", "lr2_admin"),
        "PASSWORD": os.environ.get("PGPASSWORD", local.get("db_password", "")),
        "HOST": os.environ.get("PGHOST", "127.0.0.1"),
        "PORT": os.environ.get("PGPORT", "55432"),
        "TEST": {"NAME": "test_prel_lr2"},
    }
}
AUTH_USER_MODEL = "project_first_app.User"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_L10N = True
USE_TZ = True
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/"
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
X_FRAME_OPTIONS = "DENY"
```

## django_project_prel/urls.py

```python
from django.contrib import admin
from django.contrib.auth.views import LoginView
from django.urls import include, path
from project_first_app import views
from hotels import views as hotel_views

urlpatterns = [
    path("", hotel_views.room_list, name="home"),
    path("hotels/", include("hotels.urls")),
    path("admin/", admin.site.urls),
    path("accounts/login/", LoginView.as_view(template_name="login.jinja"), name="login"),
    path("accounts/register/", views.register, name="register"),
    path("accounts/logout/", views.logout_user, name="logout"),
    path("practice/", include("project_first_app.urls")),
    path("owner/<int:owner_id>/", views.owner_detail),
]
```

## django_project_prel/wsgi.py

```python
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_project_prel.settings")
application = get_wsgi_application()
```

## hotels/__init__.py

```python

```

## hotels/admin.py

```python
from django.contrib import admin
from .models import Hotel, Room, Amenity, Booking, Review
from project_first_app.search import UnicodeSearchAdminMixin


@admin.register(Hotel)
class HotelAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ["name", "city", "owner_name", "address"]
    search_fields = ["name", "city", "owner_name"]
    list_filter = ["city"]


@admin.register(Room)
class RoomAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ["number", "hotel", "room_type", "price", "capacity"]
    list_filter = ["hotel", "room_type", "amenities"]
    search_fields = ["number", "hotel__name"]
    filter_horizontal = ["amenities"]
    list_select_related = ["hotel"]


@admin.register(Booking)
class BookingAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ["id", "user", "room", "check_in", "check_out", "status"]
    list_filter = ["status", "room__hotel", "check_in"]
    search_fields = ["user__username", "user__first_name", "user__last_name", "room__hotel__name"]
    readonly_fields = ["price_per_night", "checked_in_at", "checked_out_at", "created_at"]
    list_select_related = ["user", "room__hotel"]

    def has_delete_permission(self, request, obj=None):
        # Историю фактического проживания сохраняем для отчёта.
        return False


@admin.register(Review)
class ReviewAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ["room", "user", "rating", "stay_start", "stay_end"]
    list_filter = ["rating", "room__hotel"]
    search_fields = ["text", "user__username"]
    list_select_related = ["room__hotel", "user"]


admin.site.register(Amenity)
admin.site.site_header = "ЛР2 · Управление отелями и практиками"
admin.site.site_title = "Прель Александр · К3441"
admin.site.index_title = "Управление учебными данными"
```

## hotels/forms.py

```python
from django import forms
from django.utils import timezone
from .models import Booking, Review, Hotel, Room, Amenity


class RoomFilterForm(forms.Form):
    q = forms.CharField(label="Поиск по отелю и городу", required=False)
    hotel = forms.ModelChoiceField(
        label="Отель", queryset=Hotel.objects.all(), required=False, empty_label="Все отели"
    )
    room_type = forms.ChoiceField(
        label="Тип номера", choices=[("", "Любой тип")] + Room.TYPES, required=False
    )
    guests = forms.IntegerField(label="Гостей", min_value=1, max_value=20, required=False)
    max_price = forms.DecimalField(
        label="Цена до, ₽ / ночь", min_value=1, max_digits=10, decimal_places=2, required=False
    )
    amenity = forms.ModelChoiceField(
        label="Удобство", queryset=Amenity.objects.all(), required=False, empty_label="Любое"
    )
    check_in = forms.DateField(
        label="Заезд", required=False, widget=forms.DateInput(attrs={"type": "date"})
    )
    check_out = forms.DateField(
        label="Выезд", required=False, widget=forms.DateInput(attrs={"type": "date"})
    )

    def clean(self):
        data = super().clean()
        start, end = data.get("check_in"), data.get("check_out")
        if bool(start) != bool(end):
            raise forms.ValidationError("Для поиска свободных номеров укажите обе даты.")
        if start and end:
            if start < timezone.localdate():
                self.add_error("check_in", "Дата заезда не может быть в прошлом.")
            if end <= start:
                self.add_error("check_out", "Выезд должен быть позже заезда.")
        return data


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["check_in", "check_out", "guests"]
        widgets = {
            key: forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
            for key in ["check_in", "check_out"]
        }

    def clean_check_in(self):
        value = self.cleaned_data["check_in"]
        if value < timezone.localdate():
            raise forms.ValidationError("Дата заезда не может быть в прошлом.")
        return value


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["stay_start", "stay_end", "rating", "text"]
        widgets = {
            "stay_start": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "stay_end": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "text": forms.Textarea(attrs={"rows": 5}),
            "rating": forms.NumberInput(attrs={"min": 1, "max": 10}),
        }
```

## hotels/management/__init__.py

```python

```

## hotels/management/commands/__init__.py

```python

```

## hotels/management/commands/seed_hotels.py

```python
"""Вымышленные отели и относительные даты для первого локального запуска."""

from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from project_first_app.models import User
from hotels.models import Amenity, Hotel, Room, Booking, Review


class Command(BaseCommand):
    help = "Добавить демонстрационные отели, не перезаписывая существующие записи"

    @transaction.atomic
    def handle(self, *args, **options):
        amenities = [
            Amenity.objects.get_or_create(name=name)[0]
            for name in ["Wi-Fi", "Завтрак", "Рабочее место", "Вид на воду", "Кондиционер"]
        ]
        rooms = []
        data = [
            (
                "Тихий берег",
                "Санкт-Петербург",
                "Набережная Учебная, 12",
                "ООО «Берег Демо»",
                "Небольшой городской отель у воды. Тихий двор, библиотека и неспешные завтраки.",
                4200,
            ),
            (
                "Лесная линия",
                "Петрозаводск",
                "Лесной переулок, 7",
                "ООО «Линия Демо»",
                "Светлые комнаты рядом с парком. Удобная отправная точка для прогулок и поездок к озеру.",
                3500,
            ),
            (
                "Дом на холме",
                "Казань",
                "Улица Примерная, 24",
                "ИП Учебный Д. Д.",
                "Камерный отель в старой части города. Современные номера и тёплый общий зал.",
                3900,
            ),
        ]
        for name, city, address, owner, description, base_price in data:
            hotel, _ = Hotel.objects.get_or_create(
                name=name,
                city=city,
                defaults={"address": address, "owner_name": owner, "description": description},
            )
            for index, (kind, label) in enumerate(Room.TYPES):
                room, created = Room.objects.get_or_create(
                    hotel=hotel,
                    number=str(101 + index),
                    defaults={
                        "room_type": kind,
                        "price": Decimal(base_price + index * 1800),
                        "capacity": index + 2,
                        "description": {
                            "standard": "Уютный номер с двуспальной кроватью, письменным столом и собственной ванной.",
                            "studio": "Просторная студия с зоной отдыха, большим окном и дополнительным спальным местом.",
                            "suite": "Две отдельные зоны для сна и отдыха. Большой стол, диван и спокойный вид из окна.",
                        }[kind],
                    },
                )
                if created:
                    room.amenities.set(
                        amenities[:3] + ([amenities[3]] if index == 2 else [amenities[4]])
                    )
                rooms.append(room)
        student = User.objects.get(username="student")
        today, now = timezone.localdate(), timezone.now()
        guest, created = User.objects.get_or_create(
            username="guest_demo", defaults={"first_name": "Вера", "last_name": "Примерова"}
        )
        if created:
            guest.set_unusable_password()
            guest.save()
        for room, user, start, end, status in [
            (rooms[0], student, 3, 6, Booking.BOOKED),
            (rooms[1], student, 0, 2, Booking.BOOKED),
            (rooms[3], guest, -5, -2, Booking.CHECKED_OUT),
            (rooms[4], guest, -1, 2, Booking.CHECKED_IN),
            (rooms[6], guest, -45, -40, Booking.CHECKED_OUT),
        ]:
            if not Booking.objects.filter(room=room, user=user).exists():
                booking = Booking.objects.create(
                    room=room,
                    user=user,
                    check_in=today + timedelta(days=start),
                    check_out=today + timedelta(days=end),
                    guests=2,
                )
                if status != Booking.BOOKED:
                    # Только фикстура: воспроизводим прошлое проживание, не меняя системные часы.
                    Booking.objects.filter(pk=booking.pk).update(
                        status=status,
                        checked_in_at=now + timedelta(days=start),
                        checked_out_at=now + timedelta(days=end)
                        if status == Booking.CHECKED_OUT
                        else None,
                    )
        reviews = [
            "Тихий номер и удобная кровать. Хорошо отдохнули после прогулок.",
            "Удобный рабочий стол и быстрый интернет. Завтраки понравились.",
            "Чисто, светло, приветливые сотрудники. Вернёмся ещё.",
            "Хорошее расположение. Вечером было спокойно.",
            "Удобно остановиться на выходные. Всё соответствовало описанию.",
            "Просторный номер, достаточно места для вещей.",
        ]
        if not rooms[0].reviews.exists():
            for index, text in enumerate(reviews):
                review = Review(
                    room=rooms[0],
                    user=guest,
                    stay_start=today - timedelta(days=10 + index * 3),
                    stay_end=today - timedelta(days=8 + index * 3),
                    rating=8 + index % 3,
                    text=text,
                )
                review.full_clean()
                review.save()
        self.stdout.write(
            self.style.SUCCESS(
                "Созданы 3 демонстрационных отеля, 9 номеров, бронирования и отзывы. Все данные вымышлены."
            )
        )
```

## hotels/migrations/0001_initial.py

```python
# Generated by Django 3.2.25 on 2026-11-21 22:11

from django.conf import settings
import django.core.validators
from django.db import migrations, models
import django.db.models.deletion
import django.db.models.expressions


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Amenity',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=80, unique=True, verbose_name='Удобство')),
            ],
            options={
                'verbose_name': 'удобство',
                'verbose_name_plural': 'удобства',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Hotel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120, verbose_name='Название')),
                ('owner_name', models.CharField(max_length=150, verbose_name='Владелец отеля')),
                ('city', models.CharField(max_length=100, verbose_name='Город')),
                ('address', models.CharField(max_length=250, verbose_name='Адрес')),
                ('description', models.TextField(verbose_name='Описание')),
            ],
            options={
                'verbose_name': 'отель',
                'verbose_name_plural': 'отели',
                'ordering': ['city', 'name', 'pk'],
            },
        ),
        migrations.CreateModel(
            name='Room',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.CharField(max_length=20, verbose_name='Номер комнаты')),
                ('room_type', models.CharField(choices=[('standard', 'Стандарт'), ('studio', 'Студия'), ('suite', 'Люкс')], max_length=20, verbose_name='Тип номера')),
                ('price', models.DecimalField(decimal_places=2, max_digits=10, validators=[django.core.validators.MinValueValidator(1)], verbose_name='Цена за ночь, ₽')),
                ('capacity', models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(20)], verbose_name='Вместимость')),
                ('description', models.TextField(verbose_name='Описание номера')),
                ('amenities', models.ManyToManyField(blank=True, related_name='rooms', to='hotels.Amenity', verbose_name='Удобства')),
                ('hotel', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='rooms', to='hotels.hotel', verbose_name='Отель')),
            ],
            options={
                'verbose_name': 'номер',
                'verbose_name_plural': 'номера',
                'ordering': ['hotel__name', 'number', 'pk'],
            },
        ),
        migrations.CreateModel(
            name='Review',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('stay_start', models.DateField(verbose_name='Начало проживания')),
                ('stay_end', models.DateField(verbose_name='Окончание проживания')),
                ('text', models.TextField(max_length=3000, verbose_name='Отзыв')),
                ('rating', models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(10)], verbose_name='Оценка от 1 до 10')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Опубликован')),
                ('room', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='reviews', to='hotels.room', verbose_name='Номер')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='reviews', to=settings.AUTH_USER_MODEL, verbose_name='Автор')),
            ],
            options={
                'verbose_name': 'отзыв',
                'verbose_name_plural': 'отзывы',
                'ordering': ['-created_at', '-pk'],
            },
        ),
        migrations.CreateModel(
            name='Booking',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('check_in', models.DateField(verbose_name='Дата заезда')),
                ('check_out', models.DateField(verbose_name='Дата выезда')),
                ('guests', models.PositiveSmallIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1)], verbose_name='Количество гостей')),
                ('status', models.CharField(choices=[('booked', 'Забронировано'), ('checked_in', 'Проживает'), ('checked_out', 'Выселен')], default='booked', max_length=20, verbose_name='Состояние')),
                ('price_per_night', models.DecimalField(decimal_places=2, editable=False, max_digits=10, verbose_name='Цена за ночь при бронировании')),
                ('checked_in_at', models.DateTimeField(blank=True, editable=False, null=True, verbose_name='Фактическое заселение')),
                ('checked_out_at', models.DateTimeField(blank=True, editable=False, null=True, verbose_name='Фактическое выселение')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Создано')),
                ('room', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='bookings', to='hotels.room', verbose_name='Номер')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='bookings', to=settings.AUTH_USER_MODEL, verbose_name='Гость')),
            ],
            options={
                'verbose_name': 'бронирование',
                'verbose_name_plural': 'бронирования',
                'ordering': ['-created_at', '-pk'],
            },
        ),
        migrations.AddConstraint(
            model_name='room',
            constraint=models.UniqueConstraint(fields=('hotel', 'number'), name='room_number_per_hotel'),
        ),
        migrations.AddConstraint(
            model_name='room',
            constraint=models.CheckConstraint(check=models.Q(('price__gte', 1)), name='room_positive_price'),
        ),
        migrations.AddConstraint(
            model_name='room',
            constraint=models.CheckConstraint(check=models.Q(('capacity__gte', 1), ('capacity__lte', 20)), name='room_valid_capacity'),
        ),
        migrations.AddConstraint(
            model_name='review',
            constraint=models.CheckConstraint(check=models.Q(('rating__gte', 1), ('rating__lte', 10)), name='review_rating_range'),
        ),
        migrations.AddConstraint(
            model_name='review',
            constraint=models.CheckConstraint(check=models.Q(('stay_end__gt', django.db.models.expressions.F('stay_start'))), name='review_valid_dates'),
        ),
        migrations.AddConstraint(
            model_name='booking',
            constraint=models.CheckConstraint(check=models.Q(('check_out__gt', django.db.models.expressions.F('check_in'))), name='booking_valid_dates'),
        ),
        migrations.AddConstraint(
            model_name='booking',
            constraint=models.CheckConstraint(check=models.Q(('guests__gte', 1)), name='booking_positive_guests'),
        ),
    ]
```

## hotels/migrations/__init__.py

```python

```

## hotels/models.py

```python
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models, transaction
from django.db.models import Q, F
from django.utils import timezone


class Hotel(models.Model):
    name = models.CharField("Название", max_length=120)
    owner_name = models.CharField("Владелец отеля", max_length=150)
    city = models.CharField("Город", max_length=100)
    address = models.CharField("Адрес", max_length=250)
    description = models.TextField("Описание")

    class Meta:
        ordering = ["city", "name", "pk"]
        verbose_name = "отель"
        verbose_name_plural = "отели"

    def __str__(self):
        return self.name


class Amenity(models.Model):
    name = models.CharField("Удобство", max_length=80, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "удобство"
        verbose_name_plural = "удобства"

    def __str__(self):
        return self.name


class Room(models.Model):
    TYPES = [("standard", "Стандарт"), ("studio", "Студия"), ("suite", "Люкс")]
    hotel = models.ForeignKey(
        Hotel, on_delete=models.PROTECT, related_name="rooms", verbose_name="Отель"
    )
    number = models.CharField("Номер комнаты", max_length=20)
    room_type = models.CharField("Тип номера", max_length=20, choices=TYPES)
    price = models.DecimalField(
        "Цена за ночь, ₽", max_digits=10, decimal_places=2, validators=[MinValueValidator(1)]
    )
    capacity = models.PositiveSmallIntegerField(
        "Вместимость", validators=[MinValueValidator(1), MaxValueValidator(20)]
    )
    description = models.TextField("Описание номера")
    amenities = models.ManyToManyField(
        Amenity, verbose_name="Удобства", related_name="rooms", blank=True
    )

    class Meta:
        ordering = ["hotel__name", "number", "pk"]
        verbose_name = "номер"
        verbose_name_plural = "номера"
        constraints = [
            models.UniqueConstraint(fields=["hotel", "number"], name="room_number_per_hotel"),
            models.CheckConstraint(check=Q(price__gte=1), name="room_positive_price"),
            models.CheckConstraint(
                check=Q(capacity__gte=1) & Q(capacity__lte=20), name="room_valid_capacity"
            ),
        ]

    def __str__(self):
        return "{} · №{}".format(self.hotel, self.number)


class Booking(models.Model):
    BOOKED, CHECKED_IN, CHECKED_OUT = "booked", "checked_in", "checked_out"
    STATUSES = [(BOOKED, "Забронировано"), (CHECKED_IN, "Проживает"), (CHECKED_OUT, "Выселен")]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="bookings",
        verbose_name="Гость",
    )
    room = models.ForeignKey(
        Room, on_delete=models.PROTECT, related_name="bookings", verbose_name="Номер"
    )
    check_in = models.DateField("Дата заезда")
    check_out = models.DateField("Дата выезда")
    guests = models.PositiveSmallIntegerField(
        "Количество гостей", default=1, validators=[MinValueValidator(1)]
    )
    status = models.CharField("Состояние", max_length=20, choices=STATUSES, default=BOOKED)
    price_per_night = models.DecimalField(
        "Цена за ночь при бронировании", max_digits=10, decimal_places=2, editable=False
    )
    checked_in_at = models.DateTimeField(
        "Фактическое заселение", null=True, blank=True, editable=False
    )
    checked_out_at = models.DateTimeField(
        "Фактическое выселение", null=True, blank=True, editable=False
    )
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "бронирование"
        verbose_name_plural = "бронирования"
        constraints = [
            models.CheckConstraint(
                check=Q(check_out__gt=F("check_in")), name="booking_valid_dates"
            ),
            models.CheckConstraint(check=Q(guests__gte=1), name="booking_positive_guests"),
        ]

    @property
    def nights(self):
        return (self.check_out - self.check_in).days

    @property
    def total_price(self):
        return self.nights * self.price_per_night

    def clean(self):
        super().clean()
        if self.check_in and self.check_out and self.check_out <= self.check_in:
            raise ValidationError({"check_out": "Выезд должен быть позже заезда."})
        if self.room_id and self.guests and self.guests > self.room.capacity:
            raise ValidationError(
                {"guests": "В номере доступно мест: {}.".format(self.room.capacity)}
            )
        if self.room_id and self.check_in and self.check_out:
            # Полуоткрытый интервал [заезд, выезд): в день выезда можно заселиться снова.
            overlaps = Booking.objects.filter(
                room_id=self.room_id, check_in__lt=self.check_out, check_out__gt=self.check_in
            ).exclude(pk=self.pk)
            if overlaps.exists():
                raise ValidationError("Этот номер уже занят на выбранные даты.")
        previous = Booking.objects.filter(pk=self.pk).first() if self.pk else None
        if previous:
            allowed = {
                self.BOOKED: [self.BOOKED, self.CHECKED_IN],
                self.CHECKED_IN: [self.CHECKED_IN, self.CHECKED_OUT],
                self.CHECKED_OUT: [self.CHECKED_OUT],
            }
            if self.status not in allowed[previous.status]:
                raise ValidationError(
                    {"status": "Допустимый порядок: бронирование → заселение → выселение."}
                )
            if previous.status != self.BOOKED:
                immutable = [
                    "user_id",
                    "room_id",
                    "check_in",
                    "check_out",
                    "guests",
                    "price_per_night",
                ]
                if any(getattr(previous, field) != getattr(self, field) for field in immutable):
                    raise ValidationError("После заселения нельзя менять условия бронирования.")
            if previous.status == self.BOOKED and self.status == self.CHECKED_IN:
                if not self.check_in <= timezone.localdate() < self.check_out:
                    raise ValidationError(
                        {"status": "Заселение доступно только в период бронирования."}
                    )
        elif self.status != self.BOOKED:
            raise ValidationError(
                {"status": "Сначала создайте бронирование, затем заселите гостя."}
            )

    def save(self, *args, **kwargs):
        with transaction.atomic():
            # Единая блокировка комнаты сериализует конкурирующие бронирования.
            self.room = Room.objects.select_for_update().get(pk=self.room_id)
            previous = Booking.objects.filter(pk=self.pk).first() if self.pk else None
            if not previous:
                self.price_per_night = self.room.price
            elif previous.room_id != self.room_id:
                self.price_per_night = self.room.price
            if self.status == self.CHECKED_IN and previous and previous.status == self.BOOKED:
                self.checked_in_at = timezone.now()
            if self.status == self.CHECKED_OUT and previous and previous.status == self.CHECKED_IN:
                self.checked_out_at = timezone.now()
            self.full_clean()
            super().save(*args, **kwargs)

    def __str__(self):
        return "Бронь №{} · {} · {}".format(self.pk or "новая", self.user, self.room)


class Review(models.Model):
    room = models.ForeignKey(
        Room, on_delete=models.CASCADE, related_name="reviews", verbose_name="Номер"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reviews",
        verbose_name="Автор",
    )
    stay_start = models.DateField("Начало проживания")
    stay_end = models.DateField("Окончание проживания")
    text = models.TextField("Отзыв", max_length=3000)
    rating = models.PositiveSmallIntegerField(
        "Оценка от 1 до 10", validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    created_at = models.DateTimeField("Опубликован", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "отзыв"
        verbose_name_plural = "отзывы"
        constraints = [
            models.CheckConstraint(
                check=Q(rating__gte=1) & Q(rating__lte=10), name="review_rating_range"
            ),
            models.CheckConstraint(
                check=Q(stay_end__gt=F("stay_start")), name="review_valid_dates"
            ),
        ]

    def clean(self):
        super().clean()
        if self.stay_start and self.stay_end and self.stay_end <= self.stay_start:
            raise ValidationError({"stay_end": "Окончание должно быть позже начала."})
        if self.stay_end and self.stay_end > timezone.localdate():
            raise ValidationError({"stay_end": "Отзыв можно оставить о завершившемся проживании."})

    def __str__(self):
        return "{} · {}/10".format(self.room, self.rating)
```

## hotels/tests.py

```python
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from threading import Barrier
from django.core.exceptions import ValidationError
from django.db import connection, close_old_connections
from django.test import TestCase, TransactionTestCase, Client
from django.urls import reverse
from django.utils import timezone
from project_first_app.models import User
from .models import Hotel, Room, Amenity, Booking, Review


class HotelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            "guest", password="MapleGarden!2026", first_name="Первый", last_name="Гость"
        )
        cls.other = User.objects.create_user("other", password="MapleGarden!2026")
        cls.staff = User.objects.create_superuser("admin", "demo@example.test", "MapleGarden!2026")
        cls.hotel = Hotel.objects.create(
            name="Тихий берег",
            city="Казань",
            address="Демо",
            owner_name="Демо",
            description="Отель",
        )
        cls.room = Room.objects.create(
            hotel=cls.hotel,
            number="101",
            room_type="standard",
            price=Decimal("4200"),
            capacity=2,
            description="Комната",
        )
        cls.today = timezone.localdate()

    def booking(self, **kwargs):
        data = {
            "user": self.user,
            "room": self.room,
            "check_in": self.today,
            "check_out": self.today + timedelta(days=2),
            "guests": 2,
        }
        data.update(kwargs)
        return Booking.objects.create(**data)

    def payload(self, **kwargs):
        data = {
            "check_in": self.today.isoformat(),
            "check_out": (self.today + timedelta(days=2)).isoformat(),
            "guests": 2,
        }
        data.update(kwargs)
        return data

    def test_guest_can_browse_but_writes_require_login(self):
        self.assertContains(self.client.get(reverse("home")), "Тихий берег")
        self.assertContains(
            self.client.get(reverse("hotels:room_detail", args=[self.room.pk])), "4200"
        )
        for action in ["booking_create", "review_create"]:
            response = self.client.post(
                reverse("hotels:" + action, args=[self.room.pk]), self.payload()
            )
            self.assertEqual(response.status_code, 302)
            self.assertIn("/accounts/login/?next=", response.url)
        self.assertEqual(Booking.objects.count(), 0)

    def test_booking_create_edit_delete_with_price_snapshot(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("hotels:booking_create", args=[self.room.pk]),
            self.payload(user=self.other.pk, status="checked_in"),
        )
        self.assertEqual(response.status_code, 302)
        booking = Booking.objects.get()
        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.status, Booking.BOOKED)
        self.assertEqual(booking.total_price, Decimal("8400"))
        self.room.price = Decimal("9999")
        self.room.save()
        response = self.client.post(
            reverse("hotels:booking_edit", args=[booking.pk]),
            self.payload(check_out=(self.today + timedelta(days=3)).isoformat()),
        )
        self.assertEqual(response.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.total_price, Decimal("12600"))
        self.assertContains(self.client.get(reverse("hotels:my_bookings")), "12600")
        delete = reverse("hotels:booking_delete", args=[booking.pk])
        self.assertEqual(self.client.get(delete).status_code, 200)
        self.assertTrue(Booking.objects.filter(pk=booking.pk).exists())
        self.assertEqual(self.client.post(delete).status_code, 302)
        self.assertFalse(Booking.objects.exists())

    def test_other_user_cannot_view_modify_or_delete_reservation(self):
        booking = self.booking()
        self.client.force_login(self.other)
        self.assertNotContains(
            self.client.get(reverse("hotels:my_bookings")), "Бронь №{}".format(booking.pk)
        )
        for action in ["booking_edit", "booking_delete"]:
            url = reverse("hotels:" + action, args=[booking.pk])
            self.assertEqual(self.client.get(url).status_code, 404)
            self.assertEqual(self.client.post(url, self.payload()).status_code, 404)
        self.assertTrue(Booking.objects.filter(pk=booking.pk).exists())

    def test_invalid_booking_dates_capacity_and_overlap(self):
        self.client.force_login(self.user)
        url = reverse("hotels:booking_create", args=[self.room.pk])
        for data in [
            self.payload(guests=3),
            self.payload(guests=0),
            self.payload(check_out=self.today.isoformat()),
            self.payload(check_in=(self.today - timedelta(days=1)).isoformat()),
            self.payload(check_in="invalid"),
        ]:
            self.assertEqual(self.client.post(url, data).status_code, 200)
            self.assertEqual(Booking.objects.count(), 0)
        self.booking()
        self.assertContains(self.client.post(url, self.payload()), "уже занят")
        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(
            self.client.post(
                url,
                self.payload(
                    check_in=(self.today + timedelta(days=2)).isoformat(),
                    check_out=(self.today + timedelta(days=3)).isoformat(),
                ),
            ).status_code,
            302,
        )

    def test_catalog_filters_availability_and_malformed_values(self):
        wifi = Amenity.objects.create(name="Wi-Fi")
        self.room.amenities.add(wifi)
        url = reverse("home")
        self.assertContains(
            self.client.get(
                url, {"q": "берег", "guests": 2, "max_price": 5000, "amenity": wifi.pk}
            ),
            "Тихий берег",
        )
        self.assertNotContains(self.client.get(url, {"guests": 3}), "Посмотреть номер")
        self.assertNotContains(self.client.get(url, {"max_price": 4000}), "Посмотреть номер")
        self.booking()
        self.assertNotContains(self.client.get(url, self.payload()), "Посмотреть номер")
        for query in [
            {"guests": "abc"},
            {"hotel": "wrong"},
            {"check_in": "2027-01-01"},
            {"check_in": "x", "check_out": "x"},
        ]:
            self.assertEqual(self.client.get(url, query).status_code, 200)

    def test_cyrillic_search_is_case_insensitive(self):
        self.assertContains(self.client.get(reverse("home"), {"q": "тиХИЙ"}), "Посмотреть номер")

    def test_catalog_pagination_keeps_filters(self):
        for i in range(8):
            Room.objects.create(
                hotel=self.hotel,
                number=str(200 + i),
                room_type="standard",
                price=1000,
                capacity=2,
                description="Комната",
            )
        response = self.client.get(reverse("home"), {"room_type": "standard", "page": 2})
        self.assertContains(response, "room_type=standard")
        self.assertEqual(response.content.decode().count("Посмотреть номер"), 3)
        self.assertEqual(self.client.get(reverse("home"), {"page": "invalid"}).status_code, 200)

    def test_review_rating_dates_author_and_html_escaping(self):
        self.client.force_login(self.user)
        url = reverse("hotels:review_create", args=[self.room.pk])
        data = {
            "stay_start": (self.today - timedelta(days=4)).isoformat(),
            "stay_end": self.today.isoformat(),
            "rating": 10,
            "text": "<script>alert(1)</script>",
            "user": self.other.pk,
        }
        for invalid in [
            {"rating": 0},
            {"rating": 11},
            {"stay_end": (self.today + timedelta(days=1)).isoformat()},
            {"stay_start": self.today.isoformat()},
        ]:
            self.assertEqual(self.client.post(url, dict(data, **invalid)).status_code, 200)
            self.assertEqual(Review.objects.count(), 0)
        self.assertEqual(self.client.post(url, data).status_code, 302)
        self.assertEqual(Review.objects.get().user, self.user)
        response = self.client.get(reverse("hotels:room_detail", args=[self.room.pk]))
        self.assertNotContains(response, data["text"])
        self.assertContains(response, "&lt;script&gt;")
        self.assertContains(response, "10 / 10")

    def test_staff_routes_reject_regular_users(self):
        booking = self.booking()
        self.client.force_login(self.user)
        for name in ["staff_bookings", "guests_report"]:
            self.assertEqual(self.client.get(reverse("hotels:" + name)).status_code, 403)
        self.assertEqual(
            self.client.post(
                reverse("hotels:change_status", args=[booking.pk]), {"action": "checked_in"}
            ).status_code,
            403,
        )
        self.assertNotContains(self.client.get(reverse("home")), "Постояльцы")

    def test_client_staff_check_in_out_and_state_transitions(self):
        booking = self.booking()
        self.client.force_login(self.staff)
        url = reverse("hotels:change_status", args=[booking.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url, {"action": Booking.CHECKED_OUT})
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.BOOKED)
        self.client.post(url, {"action": Booking.CHECKED_IN})
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.CHECKED_IN)
        self.assertIsNotNone(booking.checked_in_at)
        self.client.force_login(self.user)
        self.assertEqual(
            self.client.post(reverse("hotels:booking_delete", args=[booking.pk])).status_code, 404
        )
        self.assertEqual(
            self.client.post(
                reverse("hotels:booking_edit", args=[booking.pk]), self.payload()
            ).status_code,
            404,
        )
        self.client.force_login(self.staff)
        self.client.post(url, {"action": Booking.CHECKED_OUT})
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.CHECKED_OUT)
        self.assertIsNotNone(booking.checked_out_at)
        self.client.post(url, {"action": Booking.CHECKED_IN})
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.CHECKED_OUT)

    def test_future_booking_cannot_be_checked_in(self):
        booking = self.booking(
            check_in=self.today + timedelta(days=4), check_out=self.today + timedelta(days=6)
        )
        booking.status = Booking.CHECKED_IN
        with self.assertRaises(ValidationError):
            booking.save()

    def test_django_admin_can_check_in_and_check_out(self):
        booking = self.booking()
        self.client.force_login(self.staff)
        url = reverse("admin:hotels_booking_change", args=[booking.pk])
        data = dict(
            self.payload(),
            user=self.user.pk,
            room=self.room.pk,
            status=Booking.CHECKED_IN,
            _save="Сохранить",
        )
        self.assertEqual(self.client.post(url, data).status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.CHECKED_IN)
        data["status"] = Booking.CHECKED_OUT
        self.assertEqual(self.client.post(url, data).status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.CHECKED_OUT)

    def test_month_report_uses_actual_stay_overlap_and_hotel_filter(self):
        now = timezone.now()
        recent = self.booking(
            check_in=self.today - timedelta(days=10), check_out=self.today - timedelta(days=8)
        )
        Booking.objects.filter(pk=recent.pk).update(
            status=Booking.CHECKED_OUT,
            checked_in_at=now - timedelta(days=10),
            checked_out_at=now - timedelta(days=8),
        )
        old = self.booking(
            check_in=self.today - timedelta(days=50), check_out=self.today - timedelta(days=40)
        )
        Booking.objects.filter(pk=old.pk).update(
            status=Booking.CHECKED_OUT,
            checked_in_at=now - timedelta(days=50),
            checked_out_at=now - timedelta(days=40),
        )
        long = self.booking(
            check_in=self.today - timedelta(days=39), check_out=self.today - timedelta(days=12)
        )
        Booking.objects.filter(pk=long.pk).update(
            status=Booking.CHECKED_OUT,
            checked_in_at=now - timedelta(days=39),
            checked_out_at=now - timedelta(days=12),
        )
        future = self.booking(
            check_in=self.today + timedelta(days=4), check_out=self.today + timedelta(days=5)
        )
        self.client.force_login(self.staff)
        url = reverse("hotels:guests_report")
        response = self.client.get(url)
        for included in [recent, long]:
            self.assertContains(response, "Бронь №{}".format(included.pk))
        for excluded in [old, future]:
            self.assertNotContains(response, "Бронь №{}".format(excluded.pk))
        self.assertNotContains(self.client.get(url, {"hotel": "999999"}), "Первый Гость")
        self.assertEqual(self.client.get(url, {"hotel": "invalid"}).status_code, 200)

    def test_post_forms_enforce_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(
            client.post(
                reverse("hotels:booking_create", args=[self.room.pk]), self.payload()
            ).status_code,
            403,
        )


class BookingConcurrencyTests(TransactionTestCase):
    def test_simultaneous_bookings_only_one_wins(self):
        self.assertEqual(connection.vendor, "postgresql")
        user = User.objects.create_user("parallel")
        hotel = Hotel.objects.create(
            name="Тест", city="Демо", owner_name="Демо", address="Демо", description="Тест"
        )
        room = Room.objects.create(
            hotel=hotel,
            number="1",
            room_type="standard",
            price=1000,
            capacity=2,
            description="Тест",
        )
        barrier = Barrier(2)

        def reserve():
            close_old_connections()
            try:
                barrier.wait(timeout=10)
                Booking.objects.create(
                    user_id=user.pk,
                    room_id=room.pk,
                    check_in=timezone.localdate(),
                    check_out=timezone.localdate() + timedelta(days=2),
                    guests=1,
                )
                return "created"
            except ValidationError:
                return "rejected"
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: reserve(), range(2)))
        self.assertCountEqual(results, ["created", "rejected"])
        self.assertEqual(Booking.objects.count(), 1)
```

## hotels/urls.py

```python
from django.urls import path
from . import views

app_name = "hotels"
urlpatterns = [
    path("rooms/<int:pk>/", views.room_detail, name="room_detail"),
    path("rooms/<int:room_id>/book/", views.booking_create, name="booking_create"),
    path("rooms/<int:room_id>/review/", views.review_create, name="review_create"),
    path("my-bookings/", views.my_bookings, name="my_bookings"),
    path("bookings/<int:pk>/edit/", views.booking_edit, name="booking_edit"),
    path("bookings/<int:pk>/delete/", views.booking_delete, name="booking_delete"),
    path("staff/bookings/", views.staff_bookings, name="staff_bookings"),
    path("staff/bookings/<int:pk>/status/", views.change_status, name="change_status"),
    path("staff/guests/", views.guests_report, name="guests_report"),
]
```

## hotels/views.py

```python
from datetime import timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Avg
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from project_first_app.permissions import staff_required
from project_first_app.search import text_search
from .models import Hotel, Room, Booking, Review
from .forms import RoomFilterForm, BookingForm, ReviewForm


def room_list(request):
    form = RoomFilterForm(request.GET)
    rooms = (
        Room.objects.select_related("hotel")
        .prefetch_related("amenities")
        .annotate(average_rating=Avg("reviews__rating"))
    )
    if form.is_valid():
        data = form.cleaned_data
        if data["q"]:
            rooms = text_search(rooms, data["q"], "hotel__name", "hotel__city", "description")
        for field in ["hotel", "room_type"]:
            if data[field]:
                rooms = rooms.filter(**{field: data[field]})
        if data["guests"]:
            rooms = rooms.filter(capacity__gte=data["guests"])
        if data["max_price"]:
            rooms = rooms.filter(price__lte=data["max_price"])
        if data["amenity"]:
            rooms = rooms.filter(amenities=data["amenity"])
        if data["check_in"] and data["check_out"]:
            occupied = Booking.objects.filter(
                check_in__lt=data["check_out"], check_out__gt=data["check_in"]
            ).values("room_id")
            rooms = rooms.exclude(pk__in=occupied)
    else:
        rooms = rooms.none()
    rooms = rooms.order_by("hotel__name", "number", "pk")
    return render(
        request,
        "hotels/catalog.jinja",
        {"form": form, "page_obj": Paginator(rooms, 6).get_page(request.GET.get("page"))},
    )


def room_detail(request, pk):
    room = get_object_or_404(
        Room.objects.select_related("hotel").prefetch_related("amenities"), pk=pk
    )
    reviews = room.reviews.select_related("user")
    return render(
        request,
        "hotels/room.jinja",
        {
            "room": room,
            "page_obj": Paginator(reviews, 5).get_page(request.GET.get("page")),
            "average_rating": reviews.aggregate(value=Avg("rating"))["value"],
        },
    )


@login_required
def booking_create(request, room_id):
    room = get_object_or_404(Room.objects.select_related("hotel"), pk=room_id)
    booking = Booking(room=room, user=request.user, price_per_night=room.price)
    form = BookingForm(
        request.POST or None,
        instance=booking,
        initial={
            "check_in": timezone.localdate(),
            "check_out": timezone.localdate() + timedelta(days=1),
        },
    )
    return booking_response(
        request, form, "Бронирование номера", "Номер забронирован. Цена за ночь зафиксирована."
    )


def booking_response(request, form, title, success_message):
    if request.method == "POST" and form.is_valid():
        try:
            form.save()
        except ValidationError as error:
            form.add_error(None, " ".join(error.messages))
        else:
            messages.success(request, success_message)
            return redirect("hotels:my_bookings")
    return render(
        request,
        "hotels/booking_form.jinja",
        {
            "form": form,
            "room": form.instance.room,
            "title": title,
            "booking": form.instance,
        },
    )


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related("room__hotel")
    query = request.GET.get("q", "").strip()
    if query:
        bookings = text_search(bookings, query, "room__hotel__name", "room__hotel__city")
    status = request.GET.get("status", "")
    if status in dict(Booking.STATUSES):
        bookings = bookings.filter(status=status)
    return render(
        request,
        "hotels/bookings.jinja",
        {
            "page_obj": Paginator(bookings, 6).get_page(request.GET.get("page")),
            "statuses": Booking.STATUSES,
            "q": query,
            "status": status,
        },
    )


@login_required
def booking_edit(request, pk):
    booking = get_object_or_404(
        Booking.objects.select_related("room__hotel"),
        pk=pk,
        user=request.user,
        status=Booking.BOOKED,
    )
    form = BookingForm(request.POST or None, instance=booking)
    return booking_response(request, form, "Изменение бронирования", "Бронирование обновлено.")


@login_required
def booking_delete(request, pk):
    with transaction.atomic():
        booking = get_object_or_404(
            Booking.objects.select_for_update().select_related("room__hotel"),
            pk=pk,
            user=request.user,
            status=Booking.BOOKED,
        )
        if request.method == "POST":
            booking.delete()
            messages.success(request, "Бронирование удалено. Номер снова доступен на эти даты.")
            return redirect("hotels:my_bookings")
    return render(request, "hotels/booking_delete.jinja", {"booking": booking})


@login_required
def review_create(request, room_id):
    room = get_object_or_404(Room, pk=room_id)
    form = ReviewForm(request.POST or None, instance=Review(room=room, user=request.user))
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Отзыв опубликован.")
        return redirect("hotels:room_detail", pk=room.pk)
    return render(
        request,
        "form.jinja",
        {"form": form, "title": "Отзыв: {}".format(room), "button": "Опубликовать отзыв"},
    )


def filtered_staff_bookings(request, queryset):
    query = request.GET.get("q", "").strip()
    if query:
        queryset = text_search(
            queryset, query, "user__first_name", "user__last_name", "user__username"
        )
    hotel_id = request.GET.get("hotel", "")
    # Невалидное значение не приводит к ошибке преобразования в integer.
    if hotel_id:
        queryset = (
            queryset.filter(room__hotel_id=hotel_id)
            if hotel_id.isascii() and hotel_id.isdigit() and len(hotel_id) < 19
            else queryset.none()
        )
    return queryset


@staff_required
def staff_bookings(request):
    bookings = filtered_staff_bookings(
        request, Booking.objects.select_related("user", "room__hotel")
    )
    status = request.GET.get("status", "")
    if status in dict(Booking.STATUSES):
        bookings = bookings.filter(status=status)
    return render(
        request,
        "hotels/staff_bookings.jinja",
        {
            "page_obj": Paginator(bookings, 10).get_page(request.GET.get("page")),
            "hotels": Hotel.objects.all(),
            "statuses": Booking.STATUSES,
            "today": timezone.localdate(),
        },
    )


@staff_required
@require_POST
def change_status(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    action = request.POST.get("action")
    if action not in [Booking.CHECKED_IN, Booking.CHECKED_OUT]:
        messages.error(request, "Неизвестное действие.")
    else:
        booking.status = action
        try:
            booking.save()
        except ValidationError as error:
            messages.error(request, " ".join(error.messages))
        else:
            messages.success(
                request, "Состояние обновлено: {}.".format(booking.get_status_display())
            )
    return redirect("hotels:staff_bookings")


@staff_required
def guests_report(request):
    end = timezone.now()
    start = end - timedelta(days=30)
    guests = Booking.objects.filter(checked_in_at__lte=end).filter(
        Q(checked_out_at__isnull=True) | Q(checked_out_at__gte=start)
    )
    guests = filtered_staff_bookings(
        request, guests.select_related("user", "room__hotel")
    ).order_by("-checked_in_at", "-pk")
    return render(
        request,
        "hotels/guests.jinja",
        {
            "page_obj": Paginator(guests, 10).get_page(request.GET.get("page")),
            "hotels": Hotel.objects.all(),
            "start": timezone.localtime(start),
            "end": timezone.localtime(end),
        },
    )
```

## manage.py

```python
#!/usr/bin/env python3
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_project_prel.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)
```

## project_first_app/__init__.py

```python

```

## project_first_app/admin.py

```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Car, Ownership, DriverLicense
from .search import UnicodeSearchAdminMixin


@admin.register(User)
class CustomUserAdmin(UnicodeSearchAdminMixin, UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "Данные автовладельца",
            {
                "fields": (
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                    "is_car_owner",
                )
            },
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Данные автовладельца",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                    "is_car_owner",
                )
            },
        ),
    )
    list_display = ("username", "first_name", "last_name", "is_staff", "is_car_owner")
    list_filter = UserAdmin.list_filter + ("is_car_owner",)


@admin.register(Car)
class CarAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ("license_plate", "brand", "model_name", "color")
    search_fields = ("license_plate", "brand", "model_name")
    list_filter = ("brand", "color")


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ("owner", "car", "start_date", "end_date")
    list_select_related = ("owner", "car")


@admin.register(DriverLicense)
class DriverLicenseAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ("number", "owner", "category", "issued_at")
    list_select_related = ("owner",)
    search_fields = ("number", "owner__last_name")
```

## project_first_app/forms.py

```python
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Car


class RegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")


class OwnerCreationForm(UserCreationForm):
    """Практика 2.3: новые атрибуты вводятся в интерфейсе создания пользователя."""

    class Meta(UserCreationForm.Meta):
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
        widgets = {"birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name", "passport_number", "home_address", "nationality"):
            self.fields[name].required = True

    def save(self, commit=True):
        owner = super().save(commit=False)
        owner.is_car_owner = True
        if commit:
            owner.save()
        return owner


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["license_plate", "brand", "model_name", "color"]

    def clean_license_plate(self):
        return self.cleaned_data["license_plate"].strip().upper()
```

## project_first_app/management/__init__.py

```python

```

## project_first_app/management/commands/__init__.py

```python

```

## project_first_app/management/commands/seed_demo.py

```python
"""Повторяемая локальная демонстрация: начальные записи проходят формы admin/сайта."""

from datetime import datetime
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.test import Client
from django.utils import timezone
from project_first_app.models import User, Car, Ownership, DriverLicense


class Command(BaseCommand):
    help = "Создать вымышленные данные через формы практик; существующие записи не менять"

    @transaction.atomic
    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "first_name": "Администратор",
                "last_name": "Демо",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password("DemoAdmin!2026")
            admin.save()
        if not admin.is_superuser:
            raise CommandError("Имя admin уже занято обычным пользователем; данные не изменены.")
        student, created = User.objects.get_or_create(
            username="student", defaults={"first_name": "Студент", "last_name": "Демо"}
        )
        if created:
            student.set_password("DemoStudent!2026")
            student.save()
        client = Client()
        client.force_login(admin)

        def submit(path, data):
            response = client.post(path, data)
            if response.status_code != 302:
                context = getattr(response, "context_data", {}) or {}
                form = context.get("form") or getattr(context.get("adminform"), "form", None)
                raise CommandError(
                    "Форма {} не принята ({}): {}".format(
                        path, response.status_code, form.errors if form else ""
                    )
                )

        owners = []
        names = [
            ("Иван", "Примеров"),
            ("Мария", "Учебная"),
            ("Павел", "Макетов"),
            ("Анна", "Тестовая"),
            ("Олег", "Условный"),
            ("Вера", "Демонстрационная"),
        ]
        # Номера стабильны для уже созданных записей. Три исходных владельца, затем три через FBV.
        for number in (1, 2, 6, 3, 4, 5):
            first, last = names[number - 1]
            username = "owner_demo_{}".format(number)
            if not User.objects.filter(username=username).exists():
                data = {
                    "username": username,
                    "password1": "MapleGarden!2026",
                    "password2": "MapleGarden!2026",
                    "first_name": first,
                    "last_name": last,
                    "birth_date": "1995-05-15",
                    "passport_number": "DEMO-{:04}".format(number),
                    "home_address": "Учебный город, дом {}".format(number),
                    "nationality": "Учебные данные",
                    "is_car_owner": "on",
                    "_save": "Сохранить",
                }
                path = (
                    "/admin/project_first_app/user/add/"
                    if number in (1, 2, 6)
                    else "/practice/owners/create/"
                )
                submit(path, data)
            owners.append(User.objects.get(username=username))
        cars = []
        for number, (brand, model, color) in enumerate(
            [
                ("Lada", "Vesta", "Белый"),
                ("Toyota", "Corolla", "Синий"),
                ("Kia", "Rio", "Серый"),
                ("Skoda", "Octavia", "Белый"),
                ("Renault", "Logan", "Красный"),
                ("Hyundai", "Solaris", "Серый"),
                ("Volkswagen", "Polo", "Синий"),
            ],
            1,
        ):
            plate = "ДЕМО{:03}".format(number)
            if not Car.objects.filter(license_plate=plate).exists():
                path = (
                    "/admin/project_first_app/car/add/" if number <= 4 else "/practice/cars/create/"
                )
                submit(
                    path,
                    {
                        "license_plate": plate,
                        "brand": brand,
                        "model_name": model,
                        "color": color,
                        "_save": "Сохранить",
                    },
                )
            cars.append(Car.objects.get(license_plate=plate))
        # Два владельца имеют по три автомобиля. Общие машины переданы последовательно.
        for owner, indexes, start, end in [
            (owners[0], [0, 1, 2], "2020-01-01", "2022-01-01"),
            (owners[1], [1, 2, 3], "2022-01-01", "2024-01-01"),
        ]:
            for index in indexes:
                if not Ownership.objects.filter(owner=owner, car=cars[index]).exists():
                    submit(
                        "/admin/project_first_app/ownership/add/",
                        {
                            "owner": owner.pk,
                            "car": cars[index].pk,
                            "start_date_0": start,
                            "start_date_1": "12:00:00",
                            "end_date_0": end,
                            "end_date_1": "12:00:00",
                            "_save": "Сохранить",
                        },
                    )
        for owner in owners:
            number = int(owner.username.rsplit("_", 1)[1])
            DriverLicense.objects.get_or_create(
                number="DEMO{:06}".format(number),
                defaults={
                    "owner": owner,
                    "category": "B",
                    "issued_at": timezone.make_aware(datetime(2015, 6, 1, 12)),
                },
            )
        self.stdout.write(
            self.style.SUCCESS(
                "Практики: 3 владельца + 4 машины через Django Admin; ещё 3 + 3 через формы сайта."
            )
        )
        self.stdout.write(
            "Локальные демо-аккаунты: admin / DemoAdmin!2026; student / DemoStudent!2026"
        )
```

## project_first_app/migrations/0001_initial.py

```python
# Generated by Django 3.2.25 on 2026-11-21 22:02

from django.conf import settings
import django.contrib.auth.models
import django.contrib.auth.validators
from django.db import migrations, models
import django.db.models.deletion
import django.db.models.expressions
import django.utils.timezone


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='User',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('password', models.CharField(max_length=128, verbose_name='password')),
                ('last_login', models.DateTimeField(blank=True, null=True, verbose_name='last login')),
                ('is_superuser', models.BooleanField(default=False, help_text='Designates that this user has all permissions without explicitly assigning them.', verbose_name='superuser status')),
                ('username', models.CharField(error_messages={'unique': 'A user with that username already exists.'}, help_text='Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.', max_length=150, unique=True, validators=[django.contrib.auth.validators.UnicodeUsernameValidator()], verbose_name='username')),
                ('first_name', models.CharField(blank=True, max_length=150, verbose_name='first name')),
                ('last_name', models.CharField(blank=True, max_length=150, verbose_name='last name')),
                ('email', models.EmailField(blank=True, max_length=254, verbose_name='email address')),
                ('is_staff', models.BooleanField(default=False, help_text='Designates whether the user can log into this admin site.', verbose_name='staff status')),
                ('is_active', models.BooleanField(default=True, help_text='Designates whether this user should be treated as active. Unselect this instead of deleting accounts.', verbose_name='active')),
                ('date_joined', models.DateTimeField(default=django.utils.timezone.now, verbose_name='date joined')),
                ('birth_date', models.DateField(blank=True, null=True, verbose_name='Дата рождения')),
                ('passport_number', models.CharField(blank=True, max_length=20, verbose_name='Номер паспорта')),
                ('home_address', models.CharField(blank=True, max_length=250, verbose_name='Домашний адрес')),
                ('nationality', models.CharField(blank=True, max_length=80, verbose_name='Национальность')),
                ('is_car_owner', models.BooleanField(default=False, verbose_name='Автовладелец')),
                ('groups', models.ManyToManyField(blank=True, help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.', related_name='user_set', related_query_name='user', to='auth.Group', verbose_name='groups')),
                ('user_permissions', models.ManyToManyField(blank=True, help_text='Specific permissions for this user.', related_name='user_set', related_query_name='user', to='auth.Permission', verbose_name='user permissions')),
            ],
            options={
                'verbose_name': 'пользователь / автовладелец',
                'verbose_name_plural': 'пользователи / автовладельцы',
                'ordering': ['last_name', 'first_name', 'pk'],
            },
            managers=[
                ('objects', django.contrib.auth.models.UserManager()),
            ],
        ),
        migrations.CreateModel(
            name='Car',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('license_plate', models.CharField(max_length=15, unique=True, verbose_name='Госномер')),
                ('brand', models.CharField(max_length=20, verbose_name='Марка')),
                ('model_name', models.CharField(max_length=20, verbose_name='Модель')),
                ('color', models.CharField(blank=True, max_length=30, verbose_name='Цвет')),
            ],
            options={
                'verbose_name': 'автомобиль',
                'verbose_name_plural': 'автомобили',
                'ordering': ['brand', 'model_name', 'pk'],
            },
        ),
        migrations.CreateModel(
            name='Ownership',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('start_date', models.DateTimeField(verbose_name='Начало владения')),
                ('end_date', models.DateTimeField(blank=True, null=True, verbose_name='Окончание владения')),
                ('car', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='ownerships', to='project_first_app.car', verbose_name='Автомобиль')),
                ('owner', models.ForeignKey(limit_choices_to={'is_car_owner': True}, on_delete=django.db.models.deletion.CASCADE, related_name='ownerships', to=settings.AUTH_USER_MODEL, verbose_name='Владелец')),
            ],
            options={
                'verbose_name': 'владение',
                'verbose_name_plural': 'владения',
                'ordering': ['car', 'start_date'],
            },
        ),
        migrations.CreateModel(
            name='DriverLicense',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.CharField(max_length=10, unique=True, verbose_name='Номер удостоверения')),
                ('category', models.CharField(choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('BE', 'BE'), ('CE', 'CE'), ('DE', 'DE'), ('M', 'M')], max_length=10, verbose_name='Категория')),
                ('issued_at', models.DateTimeField(verbose_name='Дата выдачи')),
                ('owner', models.ForeignKey(limit_choices_to={'is_car_owner': True}, on_delete=django.db.models.deletion.CASCADE, related_name='driver_licenses', to=settings.AUTH_USER_MODEL, verbose_name='Владелец')),
            ],
            options={
                'verbose_name': 'водительское удостоверение',
                'verbose_name_plural': 'водительские удостоверения',
            },
        ),
        migrations.AddField(
            model_name='car',
            name='owners',
            field=models.ManyToManyField(related_name='cars', through='project_first_app.Ownership', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddConstraint(
            model_name='ownership',
            constraint=models.CheckConstraint(check=models.Q(('end_date__isnull', True), ('end_date__gt', django.db.models.expressions.F('start_date')), _connector='OR'), name='ownership_valid_dates'),
        ),
    ]
```

## project_first_app/migrations/__init__.py

```python

```

## project_first_app/models.py

```python
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Q, F
from django.utils import timezone


class User(AbstractUser):
    """В практике 2.3 автовладелец становится пользователем системы."""

    birth_date = models.DateField("Дата рождения", null=True, blank=True)
    passport_number = models.CharField("Номер паспорта", max_length=20, blank=True)
    home_address = models.CharField("Домашний адрес", max_length=250, blank=True)
    nationality = models.CharField("Национальность", max_length=80, blank=True)
    is_car_owner = models.BooleanField("Автовладелец", default=False)

    class Meta:
        ordering = ["last_name", "first_name", "pk"]
        verbose_name = "пользователь / автовладелец"
        verbose_name_plural = "пользователи / автовладельцы"

    def __str__(self):
        return self.get_full_name() or self.username

    def clean(self):
        super().clean()
        if self.birth_date and self.birth_date > timezone.localdate():
            raise ValidationError({"birth_date": "Дата рождения не может быть в будущем."})


class Car(models.Model):
    license_plate = models.CharField("Госномер", max_length=15, unique=True)
    brand = models.CharField("Марка", max_length=20)
    model_name = models.CharField("Модель", max_length=20)
    color = models.CharField("Цвет", max_length=30, blank=True)
    owners = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through="Ownership", related_name="cars"
    )

    class Meta:
        ordering = ["brand", "model_name", "pk"]
        verbose_name = "автомобиль"
        verbose_name_plural = "автомобили"

    def __str__(self):
        return "{} {} · {}".format(self.brand, self.model_name, self.license_plate)


class Ownership(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Владелец",
        limit_choices_to={"is_car_owner": True},
        related_name="ownerships",
    )
    car = models.ForeignKey(
        Car, on_delete=models.CASCADE, verbose_name="Автомобиль", related_name="ownerships"
    )
    start_date = models.DateTimeField("Начало владения")
    end_date = models.DateTimeField("Окончание владения", null=True, blank=True)

    class Meta:
        ordering = ["car", "start_date"]
        verbose_name = "владение"
        verbose_name_plural = "владения"
        constraints = [
            models.CheckConstraint(
                check=Q(end_date__isnull=True) | Q(end_date__gt=F("start_date")),
                name="ownership_valid_dates",
            )
        ]

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError({"end_date": "Окончание должно быть позже начала."})
        if self.car_id and self.start_date:
            others = Ownership.objects.filter(car_id=self.car_id).exclude(pk=self.pk)
            if self.end_date:
                others = others.filter(start_date__lt=self.end_date)
            if others.filter(Q(end_date__isnull=True) | Q(end_date__gt=self.start_date)).exists():
                raise ValidationError("Период пересекается с другим владением этим автомобилем.")

    def save(self, *args, **kwargs):
        # Блокируем автомобиль, чтобы две параллельные записи не пересекли периоды.
        with transaction.atomic():
            Car.objects.select_for_update().get(pk=self.car_id)
            self.full_clean()
            super().save(*args, **kwargs)

    def __str__(self):
        return "{} → {}".format(self.owner, self.car)


class DriverLicense(models.Model):
    CATEGORIES = [(value, value) for value in ("A", "B", "C", "D", "BE", "CE", "DE", "M")]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="driver_licenses",
        verbose_name="Владелец",
        limit_choices_to={"is_car_owner": True},
    )
    number = models.CharField("Номер удостоверения", max_length=10, unique=True)
    category = models.CharField("Категория", max_length=10, choices=CATEGORIES)
    issued_at = models.DateTimeField("Дата выдачи")

    class Meta:
        verbose_name = "водительское удостоверение"
        verbose_name_plural = "водительские удостоверения"

    def __str__(self):
        return "{} · {}".format(self.number, self.category)
```

## project_first_app/permissions.py

```python
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied


def staff_required(view):
    @wraps(view)
    @login_required
    def wrapped(request, *args, **kwargs):
        if not (request.user.is_staff or request.user.is_superuser):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapped


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser
```

## project_first_app/search.py

```python
"""Поиск кириллицы независимо от системной локали PostgreSQL (требуется ICU)."""

from django.db.models import Q
from django.db.models.functions import Collate, Lower


def text_search(queryset, text, *fields, exact=False):
    if not text:
        return queryset
    aliases = {
        "search_{}".format(i): Lower(Collate(field, "und-x-icu")) for i, field in enumerate(fields)
    }
    condition = Q()
    for alias in aliases:
        condition |= Q(**{alias + ("__exact" if exact else "__contains"): text.lower()})
    return queryset.alias(**aliases).filter(condition)


class UnicodeSearchAdminMixin:
    def get_search_results(self, request, queryset, search_term):
        return text_search(queryset, search_term.strip(), *self.search_fields), False
```

## project_first_app/tests.py

```python
from datetime import timedelta
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from .models import User, Car, Ownership


class PracticeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user("staff", password="StrongTest!2026", is_staff=True)
        cls.user = User.objects.create_user("user", password="StrongTest!2026")
        cls.owner = User.objects.create_user(
            "owner", first_name="Анна", last_name="Примерова", is_car_owner=True
        )
        cls.car = Car.objects.create(
            license_plate="А001", brand="Lada", model_name="Vesta", color="Белый"
        )

    def test_registration_cannot_elevate_privileges(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "password1": "MapleGarden!2026",
                "password2": "MapleGarden!2026",
                "is_staff": "on",
                "is_superuser": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="newuser")
        self.assertFalse(user.is_staff or user.is_superuser or user.is_car_owner)
        self.assertTrue(user.check_password("MapleGarden!2026"))

    def test_practice_is_staff_only_including_write_endpoints(self):
        paths = [
            reverse("practice:owner_list"),
            reverse("practice:owner_detail", args=[self.owner.pk]),
            reverse("practice:owner_create"),
            reverse("practice:car_list"),
            reverse("practice:car_create"),
            reverse("practice:car_detail", args=[self.car.pk]),
            reverse("practice:car_update", args=[self.car.pk]),
            reverse("practice:car_delete", args=[self.car.pk]),
        ]
        for path in paths:
            self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.user)
        for path in paths:
            self.assertEqual(self.client.get(path).status_code, 403)
            self.assertEqual(self.client.post(path, {}).status_code, 403)
        self.assertTrue(Car.objects.filter(pk=self.car.pk).exists())

    def test_owner_form_saves_custom_user_fields_and_hashed_password(self):
        self.client.force_login(self.staff)
        data = {
            "username": "newowner",
            "first_name": "Иван",
            "last_name": "Учебный",
            "birth_date": "2000-03-10",
            "passport_number": "DEMO-1111",
            "home_address": "Учебный дом",
            "nationality": "Демо",
            "password1": "AnotherOwner!2026",
            "password2": "AnotherOwner!2026",
        }
        response = self.client.post(reverse("practice:owner_create"), data)
        self.assertEqual(response.status_code, 302)
        owner = User.objects.get(username="newowner")
        self.assertTrue(owner.is_car_owner)
        self.assertEqual(owner.passport_number, "DEMO-1111")
        self.assertTrue(owner.check_password(data["password1"]))
        self.assertContains(self.client.get(response.url), "Учебный дом")

    def test_owner_form_rejects_future_birth_date(self):
        self.client.force_login(self.staff)
        data = {
            "username": "future",
            "first_name": "Иван",
            "last_name": "Учебный",
            "birth_date": "2999-03-10",
            "passport_number": "DEMO",
            "home_address": "Дом",
            "nationality": "Демо",
            "password1": "FutureOwner!2026",
            "password2": "FutureOwner!2026",
        }
        self.assertContains(
            self.client.post(reverse("practice:owner_create"), data), "не может быть в будущем"
        )
        self.assertFalse(User.objects.filter(username="future").exists())

    def test_car_cbv_create_update_delete(self):
        self.client.force_login(self.staff)
        data = {
            "license_plate": "test01",
            "brand": "Toyota",
            "model_name": "Corolla",
            "color": "Синий",
        }
        self.assertEqual(self.client.post(reverse("practice:car_create"), data).status_code, 302)
        car = Car.objects.get(license_plate="TEST01")
        data["color"] = "Красный"
        self.assertEqual(
            self.client.post(reverse("practice:car_update", args=[car.pk]), data).status_code, 302
        )
        self.assertContains(
            self.client.get(reverse("practice:car_detail", args=[car.pk])), "Красный"
        )
        delete_url = reverse("practice:car_delete", args=[car.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertTrue(Car.objects.filter(pk=car.pk).exists())
        self.assertEqual(self.client.post(delete_url).status_code, 302)
        self.assertFalse(Car.objects.filter(pk=car.pk).exists())

    def test_search_filter_and_pagination(self):
        self.client.force_login(self.staff)
        for i in range(8):
            Car.objects.create(
                license_plate="ТЕСТ{}".format(i), brand="Toyota", model_name="Demo", color="Синий"
            )
        response = self.client.get(
            reverse("practice:car_list"), {"q": "Toyota", "color": "Синий", "page": 2}
        )
        self.assertContains(response, "Toyota")
        self.assertNotContains(response, "Vesta")
        self.assertEqual(len(response.context_data["object_list"]), 2)
        self.assertContains(response, "q=Toyota")
        self.assertContains(
            self.client.get(reverse("practice:owner_list"), {"q": "Анна"}), "Примерова"
        )

    def test_ownership_intersection_rejected_and_adjacent_allowed(self):
        start = timezone.now()
        end = start + timedelta(days=10)
        Ownership.objects.create(owner=self.owner, car=self.car, start_date=start, end_date=end)
        with self.assertRaises(ValidationError):
            Ownership.objects.create(
                owner=self.owner, car=self.car, start_date=start + timedelta(days=1)
            )
        Ownership.objects.create(owner=self.owner, car=self.car, start_date=end)
        self.assertEqual(self.car.ownerships.count(), 2)

    def test_ownership_invalid_dates(self):
        now = timezone.now()
        with self.assertRaises(ValidationError):
            Ownership.objects.create(owner=self.owner, car=self.car, start_date=now, end_date=now)

    def test_csrf_and_post_only_logout(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse("register"), {}).status_code, 403)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertEqual(self.client.post(reverse("logout")).status_code, 302)

    def test_admin_custom_user_fields_and_all_models(self):
        admin = User.objects.create_superuser("admin", "demo@example.test", "AdminTest!2026")
        self.client.force_login(admin)
        self.assertContains(
            self.client.get("/admin/project_first_app/user/{}/change/".format(self.owner.pk)),
            "passport_number",
        )
        for model in ["user", "car", "ownership", "driverlicense"]:
            self.assertEqual(
                self.client.get("/admin/project_first_app/{}/".format(model)).status_code, 200
            )
```

## project_first_app/urls.py

```python
from django.urls import path
from . import views

app_name = "practice"
urlpatterns = [
    path("owners/", views.owner_list, name="owner_list"),
    path("owners/create/", views.owner_create, name="owner_create"),
    path("owner/<int:owner_id>/", views.owner_detail, name="owner_detail"),
    path("cars/", views.CarListView.as_view(), name="car_list"),
    path("cars/create/", views.CarCreateView.as_view(), name="car_create"),
    path("cars/<int:pk>/", views.CarDetailView.as_view(), name="car_detail"),
    path("cars/<int:pk>/edit/", views.CarUpdateView.as_view(), name="car_update"),
    path("cars/<int:pk>/delete/", views.CarDeleteView.as_view(), name="car_delete"),
]
```

## project_first_app/views.py

```python
from django.contrib import messages
from django.contrib.auth import login, logout
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .forms import RegistrationForm, OwnerCreationForm, CarForm
from .models import User, Car
from .permissions import staff_required, StaffRequiredMixin
from .search import text_search


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Регистрация завершена.")
        return redirect("home")
    return render(
        request, "form.jinja", {"form": form, "title": "Регистрация", "button": "Создать аккаунт"}
    )


@require_POST
def logout_user(request):
    logout(request)
    return redirect("home")


@staff_required
def owner_list(request):
    owners = User.objects.filter(is_car_owner=True)
    query = request.GET.get("q", "").strip()
    if query:
        owners = text_search(owners, query, "first_name", "last_name", "username")
    return render(
        request,
        "practice/owners.jinja",
        {"page_obj": Paginator(owners, 6).get_page(request.GET.get("page")), "q": query},
    )


@staff_required
def owner_detail(request, owner_id):
    owner = get_object_or_404(
        User.objects.filter(is_car_owner=True).prefetch_related(
            "driver_licenses", "ownerships__car"
        ),
        pk=owner_id,
    )
    return render(request, "owner.html", {"owner": owner})


@staff_required
def owner_create(request):
    form = OwnerCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        owner = form.save()
        messages.success(request, "Автовладелец создан через функциональное представление.")
        return redirect("practice:owner_detail", owner_id=owner.pk)
    return render(
        request,
        "form.jinja",
        {"form": form, "title": "Новый автовладелец", "button": "Создать пользователя"},
    )


class CarListView(StaffRequiredMixin, ListView):
    model = Car
    template_name = "practice/cars.jinja"
    paginate_by = 6

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()
        cars = super().get_queryset()
        if query:
            cars = text_search(cars, query, "brand", "model_name", "license_plate")
        color = self.request.GET.get("color", "").strip()
        return text_search(cars, color, "color", exact=True) if color else cars


class CarDetailView(StaffRequiredMixin, DetailView):
    model = Car
    template_name = "practice/car.jinja"

    def get_queryset(self):
        return super().get_queryset().prefetch_related("ownerships__owner")


class CarCreateView(StaffRequiredMixin, CreateView):
    model = Car
    form_class = CarForm
    template_name = "form.jinja"
    success_url = reverse_lazy("practice:car_list")
    extra_context = {"title": "Новый автомобиль", "button": "Добавить"}


class CarUpdateView(StaffRequiredMixin, UpdateView):
    model = Car
    form_class = CarForm
    template_name = "form.jinja"
    success_url = reverse_lazy("practice:car_list")
    extra_context = {"title": "Редактирование автомобиля", "button": "Сохранить"}


class CarDeleteView(StaffRequiredMixin, DeleteView):
    model = Car
    template_name = "confirm_delete.jinja"
    success_url = reverse_lazy("practice:car_list")
    extra_context = {
        "title": "Удаление автомобиля",
        "cancel_url": reverse_lazy("practice:car_list"),
    }
```

## requirements.txt

```text
# Версия Django соответствует требованию «Django 3». Только локальная учебная работа.
Django==3.2.25
Jinja2==3.1.6
psycopg2-binary==2.9.11
```

## static/app.css

```css
:root{--ink:#203a35;--muted:#64736c;--paper:#f4f5ef;--line:#dce2d9;--accent:#28634c;--white:#fff;--danger:#9c3535}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:var(--accent);text-underline-offset:4px}h1,h2,h3{line-height:1.15;letter-spacing:-.025em}h1{font-size:clamp(30px,4vw,48px);margin:12px 0 28px}h2{font-size:25px}button,input,select,textarea{font:inherit}button,.button{display:inline-block;border:0;border-radius:8px;background:var(--accent);color:#fff;padding:11px 22px;cursor:pointer;font-weight:600;text-decoration:none}button:hover,.button:hover{background:#1c503c}.small{padding:7px 14px}.danger{background:var(--danger)}.topbar{border-bottom:1px solid var(--line);background:#fff;display:flex;justify-content:space-between;align-items:center;gap:20px;padding:20px max(24px,calc((100% - 1200px)/2))}.brand{font-weight:800;font-size:24px;text-decoration:none;white-space:nowrap}.brand span{display:block;font-size:12px;font-weight:500;letter-spacing:0;color:var(--muted)}nav{display:flex;gap:20px;align-items:center;flex-wrap:wrap}nav a{text-decoration:none}nav .user{color:var(--muted);font-size:14px}.inline{display:inline}.text-button{padding:0;background:none;color:var(--accent)}.text-button:hover{background:none;text-decoration:underline}.container{max-width:1200px;margin:auto;padding:32px 24px}.hero{padding:30px 0 36px;max-width:800px}.hero h1{font-size:clamp(36px,5vw,60px)}.hero p{color:var(--muted);max-width:660px}.eyebrow{font-size:12px;font-weight:800;letter-spacing:.12em;color:var(--accent)}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:20px}.card,.panel{background:#fff;border:1px solid var(--line);border-radius:12px;padding:26px}.card{text-decoration:none;color:var(--ink)}.card h2 a{text-decoration:none}.card p{color:var(--muted)}.heading-row{display:flex;justify-content:space-between;align-items:center;gap:20px;margin-bottom:20px}.heading-row h1{margin-bottom:0}.filters{display:flex;gap:16px;align-items:flex-end;flex-wrap:wrap;margin:20px 0 28px}.filters label{flex:1;min-width:170px}.filters>a{padding:11px 0}label{display:block;font-weight:600;font-size:14px;margin-bottom:5px}input:not([type=checkbox]),select,textarea{display:block;width:100%;border:1px solid #a7b5ac;border-radius:7px;padding:10px 12px;background:#fff;color:var(--ink)}input:focus,select:focus,textarea:focus{outline:3px solid #bed6c5;outline-offset:1px}.field{margin-bottom:20px}.help{font-size:13px;color:var(--muted);margin-top:5px}.help ul{padding-left:20px}.errorlist{color:var(--danger);padding-left:20px;font-size:14px}.narrow{max-width:620px;margin:20px auto}.table-wrap{overflow-x:auto;background:#fff;border:1px solid var(--line);border-radius:10px}table{width:100%;border-collapse:collapse;text-align:left}th,td{padding:16px 20px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:13px;color:var(--muted);font-weight:600;background:#f9faf6}tbody tr:last-child td{border-bottom:0}.actions{display:flex;align-items:center;gap:18px;flex-wrap:wrap}.notice{padding:15px 20px;background:#deeddf;border-radius:8px;margin-bottom:20px}.pagination{justify-content:center;padding:28px 0}.facts{display:grid;grid-template-columns:180px 1fr;gap:12px;margin:0}.facts dt{color:var(--muted)}.facts dd{margin:0;overflow-wrap:anywhere}.footer{font-size:13px;color:var(--muted);margin-top:30px;border-top:1px solid var(--line)}
@media(max-width:850px){.topbar{align-items:flex-start;flex-direction:column}nav{gap:12px}.heading-row{align-items:flex-start;flex-direction:column}.facts{grid-template-columns:1fr;gap:4px}.facts dd{margin-bottom:12px}.container{padding:24px 18px}.cards{grid-template-columns:1fr}}
.catalog-hero{display:grid;grid-template-columns:1.6fr 1fr;gap:60px;padding:38px 0 48px;align-items:center}.catalog-hero h1{font-size:clamp(38px,4.6vw,62px);max-width:700px;line-height:1.08;font-weight:650}.catalog-hero p{color:var(--muted);max-width:520px}.hero-note{background:#e5eacb;padding:32px;border-radius:120px 120px 12px 12px;display:flex;flex-direction:column;text-align:center;align-items:center;gap:15px;max-width:320px;justify-self:end}.hero-note strong{font:28px/1.25 Georgia,serif}.hero-note>span:last-child{font-size:12px;max-width:180px}.sun{font-size:40px;color:#a88c32;line-height:1}.search-panel{margin-bottom:45px;padding:28px}.filter-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:22px}.muted{color:var(--muted);font-size:14px}.count,.badge,.rating{display:inline-block;border-radius:6px;background:#e8eede;padding:5px 12px;color:var(--accent);font-size:13px;font-weight:600}.room-cards{grid-template-columns:repeat(3,1fr)}.room-card{padding:0;overflow:hidden}.room-art{height:165px;background:#e6d9c3;position:relative;overflow:hidden;display:grid;place-items:center}.art-studio{background:#d7dfd4}.art-suite{background:#d8e2e5}.arch{border:2px solid #fff9;width:130px;height:170px;margin-top:32px;border-radius:80px 80px 0 0;background:linear-gradient(0deg,#a5b3a1 45%,#fff4 45%);display:flex;align-items:center;justify-content:center}.arch:before{content:'';position:absolute;top:48px;width:30px;height:30px;border-radius:50%;background:#fff9}.arch span{position:relative;top:25px;font:italic 17px Georgia,serif;color:#294537}.art-label{position:absolute;left:18px;top:16px;padding:3px 10px;border-radius:20px;background:#fff9;font-size:12px}.room-body{padding:24px}.room-body h2{margin:12px 0 8px;font-size:25px}.room-body p{margin:0 0 14px;font-size:14px}.chips{display:flex;flex-wrap:wrap;gap:6px;margin:14px 0}.chips span{background:#f1f4ed;border-radius:5px;padding:3px 8px;font-size:11px;color:#506356}.room-bottom{display:flex;justify-content:space-between;gap:10px;align-items:center;margin:24px 0 18px}.room-bottom strong{font-size:22px}.room-bottom small{color:var(--muted)}.room-bottom>span:last-child{font-size:12px;color:var(--muted)}.wide{width:100%;text-align:center}.empty{grid-column:1/-1;padding:42px;text-align:center}.detail-grid{display:grid;grid-template-columns:1.7fr 1fr;gap:24px;margin:30px 0}.booking-card{align-self:start}.booking-card small{font-size:14px;font-weight:400}.reviews-heading{margin-top:48px}.review,.booking-row{margin-bottom:16px}.review-text{white-space:pre-wrap;overflow-wrap:anywhere}.booking-row{display:flex;justify-content:space-between;gap:24px;align-items:center}.booking-row h2{font-size:23px}.booking-row h2 a{text-decoration:none}.booking-row p{margin:6px 0;font-size:14px}.footer{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}.topbar{max-width:none}.topbar nav{font-size:14px;gap:16px}.errorlist+input{border-color:var(--danger)}
@media(max-width:1050px){.room-cards{grid-template-columns:repeat(2,1fr)}.filter-grid{grid-template-columns:repeat(2,1fr)}.catalog-hero{gap:24px}.topbar{align-items:flex-start;flex-direction:column}}
@media(max-width:650px){.catalog-hero,.detail-grid,.filter-grid,.room-cards{grid-template-columns:1fr}.hero-note{display:none}.catalog-hero{padding-top:18px}.catalog-hero h1{font-size:40px}.booking-row{display:block}.booking-row .actions{margin-top:20px}.room-art{height:150px}.search-panel{padding:20px}.room-bottom strong{font-size:20px}.topbar nav .user{width:100%}}
```

## templates/base.jinja

```html
<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{% block title %}ЛР2 · Django{% endblock %} — Прель Александр</title>
<link rel="icon" href="{{ static('favicon.svg') }}" type="image/svg+xml">
<link rel="stylesheet" href="{{ static('app.css') }}"></head><body>
<header class="topbar"><a class="brand" href="{{ url('home') }}">берег<span>Отели и бронирование</span></a>
<nav aria-label="Основная навигация"><a href="{{ url('home') }}">Найти номер</a>
{% if request.user.is_authenticated %}<a href="{{ url('hotels:my_bookings') }}">Мои бронирования</a>{% endif %}
{% if request.user.is_staff or request.user.is_superuser %}
<a href="{{ url('hotels:staff_bookings') }}">Управление</a><a href="{{ url('hotels:guests_report') }}">Постояльцы</a><a href="{{ url('admin:index') }}">Admin</a>
{% endif %}
{% if request.user.is_authenticated %}<span class="user">{{ request.user.get_full_name() or request.user.username }}</span>
<form method="post" action="{{ url('logout') }}" class="inline">{{ csrf_input }}<button class="text-button">Выйти</button></form>
{% else %}<a href="{{ url('login') }}">Войти</a><a class="button small" href="{{ url('register') }}">Регистрация</a>{% endif %}</nav></header>
<main class="container">{% for message in messages %}<div class="notice" role="status">{{ message }}</div>{% endfor %}
{% block content %}{% endblock %}</main>
<footer class="container footer"><span>Прель Александр · К3441 · ЛР2, вариант 1 · Учебный проект</span>
{% if request.user.is_staff or request.user.is_superuser %}<span><a href="{{ url('practice:owner_list') }}">Практики: автовладельцы</a> · <a href="{{ url('practice:car_list') }}">Автомобили</a></span>{% endif %}</footer>
</body></html>
```

## templates/confirm_delete.jinja

```html
{% extends 'base.jinja' %}{% block title %}{{ title }}{% endblock %}
{% block content %}<div class="narrow"><h1>{{ title }}</h1><div class="panel"><p>Удалить «{{ object }}»?</p>
<p class="help">Также удалится история владения этим автомобилем.</p>
<form method="post">{{ csrf_input }}<button class="danger">Подтвердить удаление</button> <a href="{{ cancel_url }}">Отмена</a></form></div></div>{% endblock %}
```

## templates/form.jinja

```html
{% extends 'base.jinja' %}
{% block title %}{{ title }}{% endblock %}
{% block content %}<div class="narrow"><p class="eyebrow">ЛР2 / ФОРМА</p><h1>{{ title }}</h1>
<form method="post" class="panel">{{ csrf_input }}{{ form.non_field_errors() }}
{% for field in form %}<div class="field">{{ field.label_tag() }}{{ field }}{% if field.help_text %}<div class="help">{{ field.help_text|safe }}</div>{% endif %}{{ field.errors }}</div>{% endfor %}
<button type="submit">{{ button|default('Сохранить') }}</button></form></div>{% endblock %}
```

## templates/hotels/booking_delete.jinja

```html
{% extends 'base.jinja' %}{% block title %}Удаление бронирования{% endblock %}
{% block content %}<div class="panel narrow"><h1>Удалить бронирование?</h1><p>{{ booking.room }} · {{ booking.check_in.strftime('%d.%m.%Y') }} — {{ booking.check_out.strftime('%d.%m.%Y') }}</p>
<p>Номер станет доступен другим гостям на эти даты.</p><form method="post">{{ csrf_input }}<div class="actions"><button class="danger">Удалить бронирование</button><a href="{{ url('hotels:my_bookings') }}">Сохранить бронь</a></div></form></div>{% endblock %}
```

## templates/hotels/booking_form.jinja

```html
{% extends 'base.jinja' %}{% block title %}{{ title }}{% endblock %}
{% block content %}<div class="narrow"><a href="{{ url('hotels:room_detail', args=[room.pk]) }}">← Вернуться к номеру</a><h1>{{ title }}</h1>
<div class="panel"><h2>{{ room.hotel.name }} · №{{ room.number }}</h2><p>{{ room.get_room_type_display() }} · до {{ room.capacity }} гостей</p>
<p><strong>{{ '%.2f'|format(booking.price_per_night) }} ₽ за ночь</strong></p>
<form method="post">{{ csrf_input }}{{ form.non_field_errors() }}{% for field in form %}<div class="field">{{ field.label_tag() }}{{ field }}{{ field.errors }}</div>{% endfor %}
<button class="wide">{% if booking.pk %}Сохранить изменения{% else %}Забронировать{% endif %}</button></form>
<p class="help">Итоговая стоимость — цена за ночь × количество ночей. Бронь можно изменить или удалить до заселения.</p></div></div>{% endblock %}
```

## templates/hotels/bookings.jinja

```html
{% extends 'base.jinja' %}{% block title %}Мои бронирования{% endblock %}
{% block content %}<p class="eyebrow">ЛИЧНЫЙ КАБИНЕТ</p><h1>Мои бронирования</h1>
<form class="filters" method="get"><label>Отель или город<input name="q" value="{{ q }}"></label><label>Состояние<select name="status"><option value="">Все состояния</option>{% for value,label in statuses %}<option value="{{ value }}" {% if status == value %}selected{% endif %}>{{ label }}</option>{% endfor %}</select></label><button>Найти</button><a href="{{ url('hotels:my_bookings') }}">Сбросить</a></form>
{% for booking in page_obj %}<article class="panel booking-row"><div><span class="badge">{{ booking.get_status_display() }}</span><h2><a href="{{ url('hotels:room_detail', args=[booking.room_id]) }}">{{ booking.room.hotel.name }} · №{{ booking.room.number }}</a></h2>
<p>{{ booking.check_in.strftime('%d.%m.%Y') }} → {{ booking.check_out.strftime('%d.%m.%Y') }} · гостей: {{ booking.guests }} · ночей: {{ booking.nights }}</p><p>Бронь №{{ booking.pk }} · {{ '%.2f'|format(booking.price_per_night) }} ₽ / ночь · <strong>Итого {{ '%.2f'|format(booking.total_price) }} ₽</strong></p></div>
<div class="actions">{% if booking.status == 'booked' %}<a href="{{ url('hotels:booking_edit', args=[booking.pk]) }}">Изменить</a><a href="{{ url('hotels:booking_delete', args=[booking.pk]) }}">Удалить</a>{% else %}<span class="muted">Проживание сохранено в истории</span>{% endif %}</div></article>
{% else %}<div class="panel empty"><h2>Бронирований пока нет</h2><p>Подберите номер и выберите даты поездки.</p><a class="button" href="{{ url('home') }}">Найти номер</a></div>{% endfor %}{% include 'pagination.jinja' %}{% endblock %}
```

## templates/hotels/catalog.jinja

```html
{% extends 'base.jinja' %}
{% block title %}Найти номер{% endblock %}
{% block content %}
<section class="catalog-hero"><div><span class="eyebrow">БЛИЖЕ К НОВЫМ ВПЕЧАТЛЕНИЯМ</span>
<h1>Ваше место<br>для хорошего отдыха.</h1><p>Выберите город, найдите удобный номер и спланируйте поездку.</p></div>
<div class="hero-note"><span class="sun" aria-hidden="true">☀</span><strong>Остановитесь.<br>Выдохните.<br>Вы уже на месте.</strong><span>Маленькие путешествия — большие воспоминания.</span></div></section>
<section class="panel search-panel" aria-label="Поиск номеров"><form method="get">
{{ form.non_field_errors() }}<div class="filter-grid">{% for field in form %}<div>{{ field.label_tag() }}{{ field }}{{ field.errors }}</div>{% endfor %}</div>
<div class="actions"><button>Подобрать номер</button><a href="{{ url('home') }}">Сбросить фильтры</a><span class="muted">Даты учитывают уже занятые номера</span></div>
</form></section>
<div class="heading-row"><div><span class="eyebrow">КОЛЛЕКЦИЯ МЕСТ</span><h2>Номера для вашей поездки</h2></div><span class="count">Найдено: {{ page_obj.paginator.count }}</span></div>
<div class="cards room-cards">{% for room in page_obj %}<article class="card room-card">
<div class="room-art art-{{ room.room_type }}" aria-hidden="true"><div class="arch"><span>{{ room.hotel.city }}</span></div><span class="art-label">{{ room.get_room_type_display() }}</span></div>
<div class="room-body"><span class="eyebrow">{{ room.hotel.city }} · ДО {{ room.capacity }} ГОСТЕЙ</span>
<h2><a href="{{ url('hotels:room_detail', args=[room.pk]) }}">{{ room.hotel.name }}</a></h2>
<p>{{ room.get_room_type_display() }} · номер {{ room.number }}</p><div class="chips">{% for item in room.amenities.all() %}<span>{{ item.name }}</span>{% endfor %}</div>
<div class="room-bottom"><span><strong>{{ '%.0f'|format(room.price) }} ₽</strong><small> / ночь</small></span>
<span>{% if room.average_rating %}★ {{ '%.1f'|format(room.average_rating) }} / 10{% else %}Новый номер{% endif %}</span></div>
<a class="button wide" href="{{ url('hotels:room_detail', args=[room.pk]) }}">Посмотреть номер →</a></div></article>
{% else %}<div class="panel empty"><h2>Номеров не найдено</h2><p>Измените даты или смягчите условия поиска.</p></div>{% endfor %}</div>
{% include 'pagination.jinja' %}
{% endblock %}
```

## templates/hotels/guests.jinja

```html
{% extends 'base.jinja' %}{% block title %}Постояльцы за месяц{% endblock %}
{% block content %}<p class="eyebrow">ОТЧЁТ ДЛЯ АДМИНИСТРАТОРА</p><h1>Постояльцы за месяц</h1><p class="muted">Последние 30 суток: {{ start.strftime('%d.%m.%Y %H:%M') }} — {{ end.strftime('%d.%m.%Y %H:%M') }}. Включены гости, фактически проживавшие хотя бы часть этого периода.</p>
{% include 'hotels/staff_filters.jinja' %}<div class="table-wrap"><table><thead><tr><th>Гость</th><th>Отель / номер</th><th>Заселение</th><th>Выселение</th><th>Гостей</th></tr></thead><tbody>
{% for booking in page_obj %}<tr><td>{{ booking.user }}<br><small>Бронь №{{ booking.pk }}</small></td><td>{{ booking.room.hotel.name }}<br>№{{ booking.room.number }}</td>
<td>{{ booking.checked_in_at.astimezone(start.tzinfo).strftime('%d.%m.%Y %H:%M') }}</td><td>{% if booking.checked_out_at %}{{ booking.checked_out_at.astimezone(start.tzinfo).strftime('%d.%m.%Y %H:%M') }}{% else %}Проживает{% endif %}</td><td>{{ booking.guests }}</td></tr>
{% else %}<tr><td colspan="5">Постояльцев за период не найдено.</td></tr>{% endfor %}</tbody></table></div>{% include 'pagination.jinja' %}{% endblock %}
```

## templates/hotels/room.jinja

```html
{% extends 'base.jinja' %}{% block title %}{{ room.hotel.name }} · {{ room.number }}{% endblock %}
{% block content %}<a href="{{ url('home') }}">← Все номера</a>
<div class="heading-row"><div><p class="eyebrow">{{ room.hotel.city }} · {{ room.get_room_type_display() }}</p><h1>{{ room.hotel.name }} · №{{ room.number }}</h1></div>
{% if average_rating %}<span class="rating">★ {{ '%.1f'|format(average_rating) }} / 10</span>{% endif %}</div>
<div class="detail-grid"><section class="panel"><h2>О номере</h2><p>{{ room.description }}</p>
<div class="chips">{% for item in room.amenities.all() %}<span>{{ item.name }}</span>{% endfor %}</div>
<h2>Об отеле</h2><p>{{ room.hotel.description }}</p><dl class="facts"><dt>Адрес</dt><dd>{{ room.hotel.address }}</dd><dt>Владелец</dt><dd>{{ room.hotel.owner_name }}</dd></dl></section>
<aside class="panel booking-card"><span class="eyebrow">ВАШЕ ПРОЖИВАНИЕ</span><h2>{{ '%.0f'|format(room.price) }} ₽ <small>/ ночь</small></h2><p>До {{ room.capacity }} гостей · {{ room.get_room_type_display() }}</p>
<a class="button wide" href="{{ url('hotels:booking_create', args=[room.pk]) }}">Выбрать даты и забронировать</a><p class="help">Заезд и выезд в разные дни. Стоимость рассчитывается за количество ночей. Онлайн-оплата не требуется.</p></aside></div>
<div class="heading-row reviews-heading"><div><span class="eyebrow">ВПЕЧАТЛЕНИЯ ГОСТЕЙ</span><h2>Отзывы о номере ({{ page_obj.paginator.count }})</h2></div>
<a class="button" href="{{ url('hotels:review_create', args=[room.pk]) }}">Оставить отзыв</a></div>
{% for review in page_obj %}<article class="panel review"><div class="heading-row"><strong>{{ review.user.get_full_name() or review.user.username }}</strong><span class="rating">{{ review.rating }} / 10</span></div>
<p class="muted">Проживание: {{ review.stay_start.strftime('%d.%m.%Y') }} — {{ review.stay_end.strftime('%d.%m.%Y') }}</p><p class="review-text">{{ review.text }}</p></article>
{% else %}<div class="panel"><p>Здесь пока нет отзывов. Поделитесь впечатлениями после поездки.</p></div>{% endfor %}
{% include 'pagination.jinja' %}{% endblock %}
```

## templates/hotels/staff_bookings.jinja

```html
{% extends 'base.jinja' %}{% block title %}Управление бронированиями{% endblock %}
{% block content %}<p class="eyebrow">ДЛЯ АДМИНИСТРАТОРА</p><h1>Управление бронированиями</h1><p class="muted">Заселяйте гостя в период бронирования. Для выселения он должен быть заселён.</p>
{% include 'hotels/staff_filters.jinja' %}<div class="table-wrap"><table><thead><tr><th>Гость</th><th>Отель / номер</th><th>Даты</th><th>Состояние</th><th>Действия</th></tr></thead><tbody>
{% for booking in page_obj %}<tr><td>{{ booking.user }}<br><small>Бронь №{{ booking.pk }} · гостей {{ booking.guests }}</small></td><td>{{ booking.room.hotel.name }}<br>№{{ booking.room.number }}</td><td>{{ booking.check_in.strftime('%d.%m.%Y') }}<br>{{ booking.check_out.strftime('%d.%m.%Y') }}</td><td><span class="badge">{{ booking.get_status_display() }}</span></td>
<td>{% if booking.status == 'checked_in' or (booking.status == 'booked' and booking.check_in <= today and booking.check_out > today) %}<form method="post" action="{{ url('hotels:change_status', args=[booking.pk]) }}">{{ csrf_input }}
{% if booking.status == 'booked' %}<button class="small" name="action" value="checked_in">Заселить</button>{% else %}<button class="small" name="action" value="checked_out">Выселить</button>{% endif %}</form>{% endif %}
{% if request.user.is_superuser or perms.hotels.change_booking %}<a href="{{ url('admin:hotels_booking_change', args=[booking.pk]) }}">Открыть в Admin</a>{% endif %}</td></tr>
{% else %}<tr><td colspan="5">Бронирований по этим условиям нет.</td></tr>{% endfor %}</tbody></table></div>{% include 'pagination.jinja' %}{% endblock %}
```

## templates/hotels/staff_filters.jinja

```html
<form class="filters" method="get"><label>Гость<input name="q" value="{{ request.GET.get('q','') }}" placeholder="Имя, фамилия или логин"></label>
<label>Отель<select name="hotel"><option value="">Все отели</option>{% for hotel in hotels %}<option value="{{ hotel.pk }}" {% if request.GET.get('hotel') == hotel.pk|string %}selected{% endif %}>{{ hotel.name }}</option>{% endfor %}</select></label>
{% if statuses is defined %}<label>Состояние<select name="status"><option value="">Все состояния</option>{% for value,label in statuses %}<option value="{{ value }}" {% if request.GET.get('status') == value %}selected{% endif %}>{{ label }}</option>{% endfor %}</select></label>{% endif %}
<button>Показать</button><a href="{{ request.path }}">Сбросить</a></form>
```

## templates/login.jinja

```html
{% extends 'base.jinja' %}{% block title %}Вход{% endblock %}
{% block content %}<div class="narrow"><p class="eyebrow">ЛИЧНЫЙ КАБИНЕТ</p><h1>Вход в систему</h1>
<form method="post" class="panel">{{ csrf_input }}{{ form.non_field_errors() }}
{% for field in form %}<div class="field">{{ field.label_tag() }}{{ field }}{{ field.errors }}</div>{% endfor %}
<input type="hidden" name="next" value="{{ next|default('') }}"><button>Войти</button></form>
<p>Нет аккаунта? <a href="{{ url('register') }}">Зарегистрироваться</a></p></div>{% endblock %}
```

## templates/owner.html

```html
{% extends 'practice/owner.jinja' %}
```

## templates/pagination.jinja

```html
{% if page_obj.paginator.num_pages > 1 %}<nav class="pagination" aria-label="Пагинация">
{% if page_obj.has_previous() %}<a href="{{ page_link(request, page_obj.previous_page_number()) }}">← Назад</a>{% endif %}
<span>Страница {{ page_obj.number }} из {{ page_obj.paginator.num_pages }}</span>
{% if page_obj.has_next() %}<a href="{{ page_link(request, page_obj.next_page_number()) }}">Далее →</a>{% endif %}
</nav>{% endif %}
```

## templates/practice/car.jinja

```html
{% extends 'base.jinja' %}{% block title %}{{ object }}{% endblock %}
{% block content %}<p class="eyebrow">АВТОМОБИЛЬ · DETAILVIEW</p><h1>{{ object.brand }} {{ object.model_name }}</h1><p>{{ object.license_plate }} · {{ object.color }}</p>
<div class="actions"><a class="button" href="{{ url('practice:car_update', args=[object.pk]) }}">Редактировать</a><a href="{{ url('practice:car_delete', args=[object.pk]) }}">Удалить</a></div>
<h2>Владельцы</h2><div class="table-wrap"><table><thead><tr><th>Владелец</th><th>С</th><th>По</th></tr></thead><tbody>{% for record in object.ownerships.all() %}<tr><td>{{ record.owner }}</td><td>{{ record.start_date|date_ru }}</td><td>{{ record.end_date|date_ru if record.end_date else 'По настоящее время' }}</td></tr>{% else %}<tr><td colspan="3">История пуста.</td></tr>{% endfor %}</tbody></table></div>{% endblock %}
```

## templates/practice/cars.jinja

```html
{% extends 'base.jinja' %}{% block title %}Автомобили{% endblock %}
{% block content %}<p class="eyebrow">ПРАКТИКА 2.2 · CBV</p><div class="heading-row"><h1>Автомобили</h1><a class="button" href="{{ url('practice:car_create') }}">Добавить автомобиль</a></div>
<form class="filters"><label>Поиск<input name="q" value="{{ request.GET.get('q', '') }}" placeholder="Марка, модель, госномер"></label><label>Цвет<input name="color" value="{{ request.GET.get('color', '') }}" placeholder="Например, белый"></label><button>Найти</button><a href="{{ url('practice:car_list') }}">Сбросить</a></form>
<div class="cards">{% for car in object_list %}<article class="card"><span class="eyebrow">{{ car.license_plate }}</span><h2><a href="{{ url('practice:car_detail', args=[car.pk]) }}">{{ car.brand }} {{ car.model_name }}</a></h2><p>{{ car.color or 'Цвет не указан' }}</p><div class="actions"><a href="{{ url('practice:car_update', args=[car.pk]) }}">Редактировать</a><a href="{{ url('practice:car_delete', args=[car.pk]) }}">Удалить</a></div></article>{% else %}<p>Автомобили не найдены.</p>{% endfor %}</div>
{% include 'pagination.jinja' %}{% endblock %}
```

## templates/practice/owner.jinja

```html
{% extends 'base.jinja' %}{% block title %}{{ owner }}{% endblock %}
{% block content %}<p class="eyebrow">КАРТОЧКА АВТОВЛАДЕЛЬЦА · FBV</p><h1>{{ owner }}</h1>
<div class="panel"><dl class="facts"><dt>Дата рождения</dt><dd>{{ owner.birth_date|date_ru }}</dd><dt>Паспорт</dt><dd>{{ owner.passport_number or '—' }}</dd><dt>Адрес</dt><dd>{{ owner.home_address or '—' }}</dd><dt>Национальность</dt><dd>{{ owner.nationality or '—' }}</dd></dl></div>
<h2>История владения</h2><div class="table-wrap"><table><thead><tr><th>Автомобиль</th><th>Начало</th><th>Окончание</th></tr></thead><tbody>
{% for record in owner.ownerships.all() %}<tr><td><a href="{{ url('practice:car_detail', args=[record.car_id]) }}">{{ record.car }}</a></td><td>{{ record.start_date|date_ru }}</td><td>{{ record.end_date|date_ru if record.end_date else 'По настоящее время' }}</td></tr>{% else %}<tr><td colspan="3">Нет записей.</td></tr>{% endfor %}</tbody></table></div>
<h2>Водительские удостоверения</h2><ul>{% for license in owner.driver_licenses.all() %}<li>{{ license.number }} · {{ license.category }} · {{ license.issued_at|date_ru }}</li>{% else %}<li>Нет удостоверений.</li>{% endfor %}</ul>
<a href="{{ url('practice:owner_list') }}">← Все владельцы</a>{% endblock %}
```

## templates/practice/owners.jinja

```html
{% extends 'base.jinja' %}{% block title %}Автовладельцы{% endblock %}
{% block content %}<p class="eyebrow">ПРАКТИКИ 2.1–2.3 · FBV</p><div class="heading-row"><h1>Автовладельцы</h1><a class="button" href="{{ url('practice:owner_create') }}">Добавить владельца</a></div>
<form class="filters" method="get"><label>Поиск по имени<input name="q" value="{{ q }}" placeholder="Фамилия или имя"></label><button>Найти</button><a href="{{ url('practice:owner_list') }}">Сбросить</a></form>
<div class="table-wrap"><table><thead><tr><th>Владелец</th><th>Логин</th><th>Дата рождения</th><th>Карточка</th></tr></thead><tbody>
{% for owner in page_obj %}<tr><td>{{ owner }}</td><td>{{ owner.username }}</td><td>{{ owner.birth_date|date_ru }}</td><td><a href="{{ url('practice:owner_detail', args=[owner.pk]) }}">Открыть</a></td></tr>
{% else %}<tr><td colspan="4">Владельцы не найдены.</td></tr>{% endfor %}</tbody></table></div>
{% include 'pagination.jinja' %}{% endblock %}
```

## tools/local_django.py

```python
"""Запуск учебного Django с отдельным локальным кластером для каждой лабораторной."""

import argparse
import json
import os
from pathlib import Path
import secrets
import shlex
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def pg_binary(name):
    path = Path("/opt/homebrew/opt/postgresql@16/bin") / name
    if path.is_file():
        return str(path)
    executable = shutil.which(name)
    if executable:
        return executable
    raise SystemExit(f"Добавьте PostgreSQL 16 в PATH: не найден {name}")


class LocalLab:
    def __init__(self, number):
        self.number = number
        self.local = ROOT / f".local/lr{number}"
        self.data = self.local / "postgres"
        self.db_name = f"prel_lr{number}"
        self.db_user = f"lr{number}_admin"
        self.db_port = os.environ.get("PGPORT", str(55430 + number))
        self.lab = ROOT
        self.python = ROOT / f".venv-lr{number}/bin/python"

    def running(self):
        return (
            self.data.is_dir()
            and subprocess.run(
                [pg_binary("pg_ctl"), "-D", self.data, "status"], capture_output=True
            ).returncode
            == 0
        )

    def start_db(self):
        self.local.mkdir(mode=0o700, parents=True, exist_ok=True)
        config_file = self.local / "config.json"
        if not config_file.exists():
            if (self.data / "PG_VERSION").exists():
                raise SystemExit(f"Восстановите {config_file} для существующего кластера.")
            config = {
                "secret_key": secrets.token_urlsafe(50),
                "db_password": secrets.token_urlsafe(24),
            }
            with os.fdopen(
                os.open(config_file, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w"
            ) as target:
                json.dump(config, target)
        config = json.loads(config_file.read_text())
        if not (self.data / "PG_VERSION").exists():
            with tempfile.NamedTemporaryFile(mode="w", dir=self.local) as password:
                password.write(config["db_password"] + "\n")
                password.flush()
                subprocess.run(
                    [
                        pg_binary("initdb"),
                        "-D",
                        self.data,
                        "-U",
                        self.db_user,
                        "--encoding=UTF8",
                        "--locale=C",
                        "--auth-host=scram-sha-256",
                        "--auth-local=scram-sha-256",
                        "--pwfile=" + password.name,
                    ],
                    check=True,
                )
        if not self.running():
            options = shlex.join(["-h", "127.0.0.1", "-p", self.db_port, "-c", "unix_socket_directories="])
            subprocess.run(
                [
                    pg_binary("pg_ctl"),
                    "-D",
                    self.data,
                    "-l",
                    self.local / "postgres.log",
                    "-o",
                    options,
                    "-w",
                    "start",
                ],
                check=True,
            )
        env = dict(os.environ, PGPASSWORD=config["db_password"])
        args = ["-h", "127.0.0.1", "-p", self.db_port, "-U", self.db_user]
        query = f"SELECT 1 FROM pg_database WHERE datname='{self.db_name}'"
        result = subprocess.run(
            [pg_binary("psql"), *args, "-d", "postgres", "-tAc", query],
            capture_output=True,
            text=True,
            env=env,
            check=True,
        )
        if result.stdout.strip() != "1":
            subprocess.run([pg_binary("createdb"), *args, self.db_name], env=env, check=True)

    def manage(self, *args):
        subprocess.run([self.python, self.lab / "manage.py", *args], cwd=self.lab, check=True)


def run_lab(number, *, seeds, test_apps=(), practice=None):
    lab = LocalLab(number)
    parser = argparse.ArgumentParser(description=f"ЛР{number} · локальный Django + PostgreSQL")
    commands = ["setup", "start", "test", "manage", "stop-db"]
    if practice:
        commands.append("practice")
    parser.add_argument("command", choices=commands)
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command == "stop-db":
        if lab.running():
            subprocess.run(
                [pg_binary("pg_ctl"), "-D", lab.data, "-m", "fast", "-w", "stop"], check=True
            )
        return
    if not lab.python.exists():
        raise SystemExit(f"Создайте .venv-lr{number} и установите зависимости ЛР{number}.")
    lab.start_db()
    if args.command == "setup":
        lab.manage("migrate", "--noinput")
        for seed in seeds:
            lab.manage(seed)
        lab.manage("check")
    elif args.command == "start":
        lab.manage("runserver", f"127.0.0.1:{9000 + 10 * number}", "--noreload")
    elif args.command == "test":
        lab.manage("test", *test_apps, "--noinput", "--verbosity=2", *args.args)
    elif args.command == "practice":
        lab.manage(practice, *args.args)
    else:
        lab.manage(*args.args)
```

## tools/lr2.py

```python
"""Команды ЛР2; справка: python3 tools/lr2.py --help."""

from local_django import run_lab


if __name__ == "__main__":
    try:
        run_lab(2, seeds=["seed_demo", "seed_hotels"])
    except KeyboardInterrupt:
        print("\nСайт остановлен. Для остановки базы: python3 tools/lr2.py stop-db")
```

## tools/verify_django.py

```python
"""Записать результат проверки Django и PostgreSQL в отчёт лабораторной."""

from datetime import datetime
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def verify(number, description, more):
    commands = [
        ("manage", "check"),
        ("manage", "makemigrations", "--check", "--dry-run"),
        ("test",),
    ]
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    pieces = [
        f"# Протокол проверки ЛР{number}\n\nПрель Александр · К3441\n\n",
        f"Выполнено {timestamp}.\n\n",
        f"Тесты используют отдельную базу `test_prel_lr{number}`. {description}\n\n",
    ]
    failed = False
    for args in commands:
        command = [sys.executable, f"tools/lr{number}.py", *args]
        result = subprocess.run(
            command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )
        print(result.stdout)
        pieces.append(
            "## `{}`\n\nКод завершения: **{}**\n\n```text\n{}\n```\n\n".format(
                " ".join(command[1:]), result.returncode, result.stdout.rstrip()
            )
        )
        failed |= result.returncode != 0
    pieces.append(more + "\n")
    (ROOT / "docs/evidence.md").write_text("".join(pieces), encoding="utf-8")
    return int(failed)
```

## tools/verify_lr2.py

```python
"""Проверить ЛР2 на PostgreSQL и записать протокол."""

from verify_django import verify


if __name__ == "__main__":
    raise SystemExit(
        verify(
            2,
            "Проверяются практики, бронирования, роли и страницы гостиниц.",
            "Сценарий и снимки из браузера приведены в [отчёте](report.md#browser).",
        )
    )
```
