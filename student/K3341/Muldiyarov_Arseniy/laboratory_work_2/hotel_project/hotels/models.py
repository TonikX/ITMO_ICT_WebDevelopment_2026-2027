from datetime import date

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Avg


class User(AbstractUser):
    # расширяем стандартного пользователя полями гостя
    phone = models.CharField('Телефон', max_length=20, blank=True)
    birth_date = models.DateField('Дата рождения', null=True, blank=True)
    passport = models.CharField('Паспорт', max_length=20, blank=True)

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        full = self.get_full_name()
        if full:
            return full
        return self.username


class Amenity(models.Model):
    name = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Удобство'
        verbose_name_plural = 'Удобства'
        ordering = ['name']

    def __str__(self):
        return self.name


class Hotel(models.Model):
    name = models.CharField('Название', max_length=150)
    owner = models.CharField('Владелец', max_length=150)
    city = models.CharField('Город', max_length=100)
    address = models.CharField('Адрес', max_length=255)
    description = models.TextField('Описание', blank=True)
    stars = models.PositiveSmallIntegerField(
        'Звёзды', default=3,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    amenities = models.ManyToManyField(Amenity, blank=True, related_name='hotels',
                                       verbose_name='Удобства отеля')

    class Meta:
        verbose_name = 'Отель'
        verbose_name_plural = 'Отели'
        ordering = ['name']

    def __str__(self):
        return self.name

    def rooms_count(self):
        return Room.objects.filter(room_type__hotel=self).count()


class RoomType(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='room_types',
                              verbose_name='Отель')
    name = models.CharField('Тип номера', max_length=100)  # стандарт, люкс и т.д.
    description = models.TextField('Описание', blank=True)
    price = models.DecimalField('Цена за ночь', max_digits=10, decimal_places=2)
    capacity = models.PositiveSmallIntegerField('Вместимость', validators=[MinValueValidator(1)])
    amenities = models.ManyToManyField(Amenity, blank=True, related_name='room_types',
                                       verbose_name='Удобства в номере')

    class Meta:
        verbose_name = 'Тип номера'
        verbose_name_plural = 'Типы номеров'
        ordering = ['hotel', 'price']

    def __str__(self):
        return f'{self.hotel.name}: {self.name}'


class Room(models.Model):
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE, related_name='rooms',
                                  verbose_name='Тип номера')
    number = models.CharField('Номер комнаты', max_length=10)
    floor = models.PositiveSmallIntegerField('Этаж', default=1)

    class Meta:
        verbose_name = 'Номер'
        verbose_name_plural = 'Номера'
        ordering = ['room_type__hotel', 'number']
        unique_together = ['room_type', 'number']

    def __str__(self):
        return f'{self.room_type.hotel.name}, номер {self.number}'

    @property
    def hotel(self):
        return self.room_type.hotel

    def avg_rating(self):
        res = self.reviews.aggregate(avg=Avg('rating'))['avg']
        if res is None:
            return None
        return round(res, 1)

    def is_free(self, date_from, date_to, exclude_id=None):
        qs = self.reservations.filter(date_from__lt=date_to, date_to__gt=date_from)\
            .exclude(status=Reservation.CANCELLED)
        if exclude_id:
            qs = qs.exclude(pk=exclude_id)
        return not qs.exists()


class Reservation(models.Model):
    BOOKED = 'booked'
    CHECKED_IN = 'checked_in'
    CHECKED_OUT = 'checked_out'
    CANCELLED = 'cancelled'
    STATUS_CHOICES = (
        (BOOKED, 'Забронировано'),
        (CHECKED_IN, 'Заселён'),
        (CHECKED_OUT, 'Выселен'),
        (CANCELLED, 'Отменено'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='reservations', verbose_name='Гость')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reservations',
                             verbose_name='Номер')
    date_from = models.DateField('Дата заезда')
    date_to = models.DateField('Дата выезда')
    guests_count = models.PositiveSmallIntegerField('Количество гостей', default=1)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default=BOOKED)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    checked_in_at = models.DateTimeField('Фактическое заселение', null=True, blank=True)
    checked_out_at = models.DateTimeField('Фактическое выселение', null=True, blank=True)

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-date_from']

    def __str__(self):
        return f'{self.user} - {self.room} ({self.date_from} - {self.date_to})'

    def nights(self):
        return (self.date_to - self.date_from).days

    def total_price(self):
        return self.nights() * self.room.room_type.price

    def can_edit(self):
        # менять можно только пока не заселили
        return self.status == self.BOOKED

    def clean(self):
        if self.date_from and self.date_to:
            if self.date_to <= self.date_from:
                raise ValidationError('Дата выезда должна быть позже даты заезда')
            if self.room_id and self.status != self.CANCELLED:
                if not self.room.is_free(self.date_from, self.date_to, exclude_id=self.pk):
                    raise ValidationError('Номер на эти даты уже занят')


class Review(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reviews',
                             verbose_name='Номер')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                               related_name='reviews', verbose_name='Автор')
    stay_from = models.DateField('Проживал с')
    stay_to = models.DateField('Проживал по')
    text = models.TextField('Текст отзыва')
    rating = models.PositiveSmallIntegerField(
        'Оценка', validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    created_at = models.DateTimeField('Дата отзыва', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author} о {self.room}: {self.rating}/10'

    def clean(self):
        if self.stay_from and self.stay_to and self.stay_to < self.stay_from:
            raise ValidationError('Период проживания указан неверно')
        if self.stay_from and self.stay_from > date.today():
            raise ValidationError('Нельзя оставить отзыв о проживании, которое ещё не началось')
