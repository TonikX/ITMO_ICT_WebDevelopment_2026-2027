from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q, F
from django.utils import timezone

class Hotel(models.Model):
    name = models.CharField('Название', max_length=150)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='owned_hotels', verbose_name='Владелец')
    address = models.CharField('Адрес', max_length=250)
    description = models.TextField('Описание')
    class Meta:
        ordering = ['name', 'pk']
        verbose_name = 'Отель'
        verbose_name_plural = 'Отели'
    def __str__(self): return self.name

class Amenity(models.Model):
    name = models.CharField('Удобство', max_length=80, unique=True)
    class Meta:
        ordering = ['name']
        verbose_name = 'Удобство'
        verbose_name_plural = 'Удобства'
    def __str__(self): return self.name

class Room(models.Model):
    class Type(models.TextChoices):
        STANDARD = 'standard', 'Стандарт'
        DELUXE = 'deluxe', 'Делюкс'
        SUITE = 'suite', 'Люкс'
        FAMILY = 'family', 'Семейный'
    hotel = models.ForeignKey(Hotel, on_delete=models.PROTECT, related_name='rooms', verbose_name='Отель')
    number = models.CharField('Номер', max_length=12)
    room_type = models.CharField('Тип', max_length=20, choices=Type.choices)
    price = models.DecimalField('Цена за ночь', max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    capacity = models.PositiveSmallIntegerField('Вместимость', validators=[MinValueValidator(1)])
    amenities = models.ManyToManyField(Amenity, blank=True, verbose_name='Удобства')
    description = models.TextField('Описание')
    active = models.BooleanField('Доступен для бронирования', default=True)
    class Meta:
        ordering = ['hotel__name', 'number', 'pk']
        constraints = [models.UniqueConstraint(fields=['hotel','number'], name='unique_hotel_room'), models.CheckConstraint(condition=Q(price__gt=0,capacity__gte=1), name='room_positive_values')]
        verbose_name = 'Номер'
        verbose_name_plural = 'Номера'
    def __str__(self): return f'{self.hotel.name} / {self.number}'

class Booking(models.Model):
    class Status(models.TextChoices):
        RESERVED = 'reserved', 'Забронировано'
        IN = 'in', 'Заселен'
        OUT = 'out', 'Выселен'
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='bookings', verbose_name='Гость')
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name='bookings', verbose_name='Номер')
    arrival = models.DateField('Дата заезда')
    departure = models.DateField('Дата выезда')
    guests = models.PositiveSmallIntegerField('Количество гостей', validators=[MinValueValidator(1)])
    nightly_price = models.DecimalField('Цена на момент брони', max_digits=10, decimal_places=2)
    status = models.CharField('Статус', choices=Status.choices, max_length=12, default=Status.RESERVED)
    checked_in = models.DateTimeField('Фактическое заселение', null=True, blank=True)
    checked_out = models.DateTimeField('Фактическое выселение', null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-arrival','-pk']
        indexes = [models.Index(fields=['room','status','arrival','departure']), models.Index(fields=['checked_in','checked_out'])]
        constraints = [models.CheckConstraint(condition=Q(departure__gt=F('arrival'), guests__gte=1, nightly_price__gt=0), name='booking_valid_values'), models.CheckConstraint(condition=(Q(status='reserved',checked_in__isnull=True,checked_out__isnull=True)|Q(status='in',checked_in__isnull=False,checked_out__isnull=True)|Q(status='out',checked_in__isnull=False,checked_out__isnull=False,checked_out__gte=F('checked_in'))),name='booking_status_dates')]
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
    @property
    def nights(self): return (self.departure-self.arrival).days
    @property
    def total(self): return self.nights*self.nightly_price
    @property
    def editable(self): return self.status == self.Status.RESERVED
    def __str__(self): return f'#{self.pk} {self.user} / {self.room}'

class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.PROTECT, related_name='review', verbose_name='Проживание')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='reviews', verbose_name='Автор')
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name='reviews', verbose_name='Номер')
    arrival = models.DateField('Начало проживания')
    departure = models.DateField('Конец проживания')
    text = models.TextField('Комментарий', max_length=2000)
    rating = models.PositiveSmallIntegerField('Оценка', validators=[MinValueValidator(1),MaxValueValidator(10)])
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-created','-pk']
        constraints = [models.CheckConstraint(condition=Q(rating__gte=1,rating__lte=10,departure__gte=F('arrival')),name='review_valid_values')]
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
    def __str__(self): return f'{self.author}: {self.rating}/10'
