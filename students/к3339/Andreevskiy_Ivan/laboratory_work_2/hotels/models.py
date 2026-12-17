from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q


class Hotel(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название')
    owner = models.CharField(max_length=200, verbose_name='Владелец')
    address = models.CharField(max_length=300, verbose_name='Адрес')
    description = models.TextField(verbose_name='Описание')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Отель'
        verbose_name_plural = 'Отели'


class Room(models.Model):
    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name='rooms'
    )
    room_type = models.CharField(max_length=100, verbose_name='Тип номера')
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Цена за ночь'
    )
    capacity = models.PositiveIntegerField(verbose_name='Вместимость')
    amenities = models.TextField(verbose_name='Удобства')

    def __str__(self):
        return f'{self.hotel.name} — {self.room_type}'

    class Meta:
        verbose_name = 'Номер'
        verbose_name_plural = 'Номера'


class Booking(models.Model):
    class Status(models.TextChoices):
        RESERVED = 'reserved', 'Забронировано'
        CHECKED_IN = 'checked_in', 'Проживает'
        CHECKED_OUT = 'checked_out', 'Выселен'

    status = models.CharField('Статус', max_length=12, choices=Status.choices, default=Status.RESERVED)
    checked_in_at = models.DateTimeField('Фактическое заселение', null=True, blank=True, editable=False)
    checked_out_at = models.DateTimeField('Фактическое выселение', null=True, blank=True, editable=False)

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    check_in = models.DateField(verbose_name='Дата заезда')
    check_out = models.DateField(verbose_name='Дата выезда')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} — {self.room}'

    def clean(self):
        super().clean()
        if self.check_in and self.check_out and self.check_in >= self.check_out:
            raise ValidationError({'check_out': 'Выезд должен быть позже заезда.'})
        if self.room_id and self.check_in and self.check_out and self.status != self.Status.CHECKED_OUT:
            if Booking.objects.filter(room_id=self.room_id, check_in__lt=self.check_out, check_out__gt=self.check_in).exclude(pk=self.pk).exclude(status=self.Status.CHECKED_OUT).exists():
                raise ValidationError('На эти даты номер уже забронирован.')

    class Meta:
        constraints = [
            models.CheckConstraint(check=Q(check_out__gt=models.F('check_in')), name='booking_valid_dates'),
            models.CheckConstraint(check=(
                Q(status='reserved', checked_in_at__isnull=True, checked_out_at__isnull=True) |
                Q(status='checked_in', checked_in_at__isnull=False, checked_out_at__isnull=True) |
                Q(status='checked_out', checked_in_at__isnull=False, checked_out_at__isnull=False, checked_out_at__gte=models.F('checked_in_at'))
            ), name='booking_valid_stay_state'),
        ]
        verbose_name = 'Бронирование' 
        verbose_name_plural = 'Бронирования'


class Review(models.Model):
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    stay_start = models.DateField(verbose_name='Начало проживания')
    stay_end = models.DateField(verbose_name='Окончание проживания')
    comment = models.TextField(verbose_name='Комментарий')
    rating = models.PositiveSmallIntegerField(verbose_name='Оценка', validators=[MinValueValidator(1), MaxValueValidator(10)])

    def __str__(self):
        return f'{self.user.username} — {self.rating}/10'

    def clean(self):
        super().clean()
        if self.stay_start and self.stay_end and self.stay_end <= self.stay_start:
            raise ValidationError({'stay_end': 'Окончание проживания должно быть позже начала.'})

    class Meta:
        constraints = [
            models.CheckConstraint(check=Q(rating__gte=1, rating__lte=10), name='review_rating_range'),
            models.CheckConstraint(check=Q(stay_end__gt=models.F('stay_start')), name='review_valid_dates'),
        ]
        verbose_name = 'Отзыв' 
        verbose_name_plural = 'Отзывы'