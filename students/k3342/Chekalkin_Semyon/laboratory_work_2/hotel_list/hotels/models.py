from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg, F, Q


class User(AbstractUser):
    # username, password, first_name, last_name, email, is_staff и тд
    # из AbstractUser => не объявляеяются
    birth_date = models.DateField('дата рождения', null=True, blank=True)
    id_number = models.CharField('номер документа', max_length=20, blank=True)


class Hotel(models.Model):
    name = models.CharField('название', max_length=100)
    owner = models.CharField('владелец', max_length=100)
    address = models.CharField('адрес', max_length=200)
    description = models.TextField('описание', blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'отель'
        verbose_name_plural = 'отели'

    def __str__(self):
        return self.name


class Amenity(models.Model):
    name = models.CharField('название', max_length=100)
    description = models.TextField('описание', blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'удобство'
        verbose_name_plural = 'удобства'

    def __str__(self):
        return self.name


class RoomType(models.Model):
    name = models.CharField('название', max_length=100)
    hotel = models.ForeignKey(
        Hotel, on_delete=models.CASCADE,
        related_name='room_types', verbose_name='отель',
    )
    price = models.DecimalField(
        'стоимость за ночь',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(1), MaxValueValidator(1000000)],
    )
    capacity = models.IntegerField(
        'вместимость',
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    description = models.TextField('описание', blank=True)
    amenities = models.ManyToManyField(
        Amenity, through='AmenityInRoom', blank=True, verbose_name='удобства',
    )

    class Meta:
        ordering = ['hotel__name', 'price']
        verbose_name = 'тип номера'
        verbose_name_plural = 'типы номеров'

    def __str__(self):
        return f'{self.hotel.name}: {self.name}'

    def get_reviews(self):
        """Отзывы о номерах этого типа.
        Переход по связям через __: review -> reservation -> room -> room_type.
        select_related сразу подтягивает бронь, автора и номер (JOIN)."""
        return (
            Review.objects
            .filter(reservation__room__room_type=self)
            .select_related('reservation__user', 'reservation__room')
        )

    def avg_rating(self):
        """Средняя оценка (SELECT AVG(rating) ...) или None, если отзывов нет."""
        return self.get_reviews().aggregate(avg=Avg('rating'))['avg']


class AmenityInRoom(models.Model):
    room_type = models.ForeignKey(
        RoomType, on_delete=models.CASCADE, verbose_name='тип номера',
    )
    amenity = models.ForeignKey(
        Amenity, on_delete=models.CASCADE, verbose_name='удобство',
    )
    quantity = models.PositiveIntegerField(
        'количество', default=1, validators=[MinValueValidator(1)],
    )

    class Meta:
        verbose_name = 'удобство в типе номера'
        verbose_name_plural = 'удобства в типах номеров'
        constraints = [
            # тк одно и то же удобство нельзя добавить к типу номера дважды
            models.UniqueConstraint(
                fields=['room_type', 'amenity'],
                name='unique_amenity_per_room_type',
            ),
        ]

    def __str__(self):
        return f'{self.amenity.name} × {self.quantity}'


class Room(models.Model):
    room_number = models.CharField('номер комнаты', max_length=10)
    room_type = models.ForeignKey(
        RoomType, on_delete=models.CASCADE,
        related_name='rooms', verbose_name='тип номера',
    )

    class Meta:
        ordering = ['room_number']
        verbose_name = 'номер'
        verbose_name_plural = 'номера'

    def __str__(self):
        return f'№{self.room_number} ({self.room_type})'


class Reservation(models.Model):
    class Status(models.TextChoices):
        BOOKED = 'booked', 'Забронирован'
        CHECKED_IN = 'checked_in', 'Заселён'
        CHECKED_OUT = 'checked_out', 'Выселен'
        CANCELLED = 'cancelled', 'Отменён'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='reservations', verbose_name='пользователь',
    )
    # PROTECT: тк номер у которого есть брони нельзя удалить молча
    room = models.ForeignKey(
        Room, on_delete=models.PROTECT,
        related_name='reservations', verbose_name='номер',
    )
    reservation_date = models.DateTimeField('дата бронирования', auto_now_add=True)
    check_in_date = models.DateField('дата заезда')
    check_out_date = models.DateField('дата выезда')
    status = models.CharField(
        'статус', max_length=20, choices=Status.choices, default=Status.BOOKED,
    )

    class Meta:
        ordering = ['-check_in_date']
        verbose_name = 'бронь'
        verbose_name_plural = 'брони'
        constraints = [
            # Страховка на уровне БД: выезд строго позже заезда
            models.CheckConstraint(
                condition=Q(check_out_date__gt=F('check_in_date')),
                name='check_out_after_check_in',
            ),
        ]

    def clean(self):
        # clean() вызывается формами и админкой (через full_clean())
        # Если какое-то поле не заполнено, его ошибку уже покажет форма
        if not (self.check_in_date and self.check_out_date and self.room_id):
            return

        if self.check_out_date <= self.check_in_date:
            raise ValidationError({
                'check_out_date': 'Дата выезда должна быть позже даты заезда.',
            })

        # Отменённая бронь номер не занимает, её не проверяем
        if self.status == self.Status.CANCELLED:
            return

        # Промежутки пересекаются, если начало одного раньше конца другого
        # И конец одного позже начала другого
        overlapping = (
            Reservation.objects
            .filter(
                room_id=self.room_id,
                check_in_date__lt=self.check_out_date,
                check_out_date__gt=self.check_in_date,
            )
            .exclude(status__in=[self.Status.CANCELLED, self.Status.CHECKED_OUT])
            .exclude(pk=self.pk)  # при редактировании не сравниваем бронь с самой собой
        )
        if overlapping.exists():
            raise ValidationError('Номер уже занят на выбранные даты.')

    @property
    def nights(self):
        """Количество ночей проживания"""
        return (self.check_out_date - self.check_in_date).days

    @property
    def total_price(self):
        """Стоимость: ночи × цена за ночь типа номера"""
        return self.nights * self.room.room_type.price

    @property
    def has_review(self):
        """Есть ли отзыв к брони.
        Если отзыва нет, обращение reservation.review выбрасывает исключение,
        а hasattr() превращает это в обычное True/False."""
        return hasattr(self, 'review')

    def __str__(self):
        return (f'{self.user} — {self.room} '
                f'({self.check_in_date:%d.%m.%Y}–{self.check_out_date:%d.%m.%Y})')


class Review(models.Model):
    # OneToOne: одна бронь - один отзыв
    reservation = models.OneToOneField(
        Reservation, on_delete=models.CASCADE,
        related_name='review', verbose_name='бронь',
    )
    text = models.TextField('текст отзыва')
    rating = models.IntegerField(
        'рейтинг',
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    created_at = models.DateTimeField('дата отзыва', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'отзыв'
        verbose_name_plural = 'отзывы'

    def clean(self):
        if self.reservation_id and \
                self.reservation.status != Reservation.Status.CHECKED_OUT:
            raise ValidationError(
                'Отзыв можно оставить только после выселения из номера.'
            )

    def __str__(self):
        return f'Отзыв {self.reservation.user} ({self.rating}/10)'
