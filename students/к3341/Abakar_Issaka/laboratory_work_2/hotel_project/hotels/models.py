from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Owner(models.Model):
    full_name = models.CharField('ФИО', max_length=150)
    phone = models.CharField('Телефон', max_length=30, blank=True)
    email = models.EmailField('Email', blank=True)

    class Meta:
        verbose_name = 'Владелец отеля'
        verbose_name_plural = 'Владельцы отелей'

    def __str__(self):
        return self.full_name


class Hotel(models.Model):
    name = models.CharField('Название', max_length=150)
    owner = models.ForeignKey(Owner, on_delete=models.PROTECT,
                              related_name='hotels', verbose_name='Владелец')
    city = models.CharField('Город', max_length=100)
    address = models.CharField('Адрес', max_length=255)
    description = models.TextField('Описание', blank=True)

    class Meta:
        verbose_name = 'Отель'
        verbose_name_plural = 'Отели'
        ordering = ['name']

    def __str__(self):
        return self.name


class Amenity(models.Model):
    name = models.CharField('Удобство', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Удобство'
        verbose_name_plural = 'Удобства'
        ordering = ['name']

    def __str__(self):
        return self.name


class RoomType(models.Model):
    name = models.CharField('Тип номера', max_length=100, unique=True)
    description = models.CharField('Описание', max_length=255, blank=True)

    class Meta:
        verbose_name = 'Тип номера'
        verbose_name_plural = 'Типы номеров'
        ordering = ['name']

    def __str__(self):
        return self.name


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
        verbose_name = 'Номер'
        verbose_name_plural = 'Номера'
        ordering = ['hotel__name', 'number']
        constraints = [
            models.UniqueConstraint(fields=['hotel', 'number'],
                                    name='unique_room_number_in_hotel'),
        ]

    def __str__(self):
        return f'{self.hotel.name}, №{self.number} ({self.room_type})'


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

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-check_in']

    def __str__(self):
        return f'{self.user} — {self.room} ({self.check_in}–{self.check_out})'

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

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author} → {self.room}: {self.rating}/10'