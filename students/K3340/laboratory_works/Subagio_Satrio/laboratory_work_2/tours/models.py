"""Модели данных для лабораторной работы №2.

Предметная область: «Список туров туристической фирмы» (вариант 4).

Структура:
    User        — расширенная модель пользователя (AbstractUser, практика 2.3)
    Tour        — тур туристической фирмы
    Reservation — бронирование тура (ассоциативная сущность M:N, практика 2.2)
    Review      — отзыв к туру с рейтингом 1–10
"""

from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class User(AbstractUser):
    """Пользователь с дополнительными атрибутами (практика 2.3, AbstractUser).

    Расширяем стандартную модель вместо отдельной таблицы-профиля:
    поля хранятся прямо в таблице пользователей.
    """

    passport_number = models.CharField(
        'номер паспорта',
        max_length=20,
        blank=True,
    )
    home_address = models.CharField(
        'домашний адрес',
        max_length=255,
        blank=True,
    )
    nationality = models.CharField(
        'национальность',
        max_length=60,
        blank=True,
    )

    class Meta:
        verbose_name = 'пользователь'
        verbose_name_plural = 'пользователи'

    def __str__(self):
        return self.get_full_name() or self.username


class Tour(models.Model):
    """Тур, предлагаемый туристической фирмой.

    Атрибуты взяты из технического задания варианта 4:
    название, турагентство, описание, период проведения, условия оплаты.
    Дополнительно хранятся цена и страна — страна нужна для отчёта
    «все проданные туры по странам».
    """

    COUNTRY_CHOICES = (
        ('RU', 'Россия'),
        ('TR', 'Турция'),
        ('EG', 'Египет'),
        ('IT', 'Италия'),
        ('JP', 'Япония'),
        ('TH', 'Таиланд'),
    )

    name = models.CharField('название тура', max_length=150)
    agency = models.CharField('турагентство', max_length=120)
    country = models.CharField(
        'страна',
        max_length=2,
        choices=COUNTRY_CHOICES,
        default='RU',
    )
    description = models.TextField('описание тура')
    start_date = models.DateField('дата начала тура')
    end_date = models.DateField('дата окончания тура')
    payment_terms = models.TextField('условия оплаты')
    price = models.DecimalField(
        'стоимость',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    created_at = models.DateTimeField('создан', auto_now_add=True)

    class Meta:
        verbose_name = 'тур'
        verbose_name_plural = 'туры'
        ordering = ('-start_date', 'name')

    def __str__(self):
        return f'{self.name} ({self.get_country_display()})'

    def get_absolute_url(self):
        # Используется generic-представлениями для редиректа после сохранения.
        return reverse('tour_detail', kwargs={'pk': self.pk})

    @property
    def duration_days(self):
        """Длительность тура в днях — не хранится в БД, вычисляется."""
        return (self.end_date - self.start_date).days + 1


class Reservation(models.Model):
    """Бронирование тура пользователем.

    Одновременно реализует два требования:
      1. связь «многие ко многим» между User и Tour через явную
         ассоциативную сущность (параметр through у Tour в admin/ORM);
      2. собственные атрибуты этой связи — количество туристов,
         дата создания и статус подтверждения.
    """

    STATUS_CHOICES = (
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reservations',
        verbose_name='пользователь',
    )
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='reservations',
        verbose_name='тур',
    )
    people_count = models.PositiveIntegerField(
        'количество туристов',
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(20)],
    )
    status = models.CharField(
        'статус',
        max_length=10,
        choices=STATUS_CHOICES,
        default='pending',
    )
    created_at = models.DateTimeField('создано', auto_now_add=True)

    class Meta:
        verbose_name = 'бронирование'
        verbose_name_plural = 'бронирования'
        ordering = ('-created_at',)
        constraints = [
            # Один пользователь не может дважды забронировать один и тот же тур.
            models.UniqueConstraint(
                fields=('user', 'tour'),
                name='unique_user_tour_reservation',
            ),
        ]

    def __str__(self):
        return f'{self.user} → {self.tour} ({self.get_status_display()})'

    @property
    def total_price(self):
        """Итоговая стоимость бронирования."""
        return self.tour.price * self.people_count


class Review(models.Model):
    """Отзыв к туру.

    По заданию сохраняются: даты тура, текст комментария, рейтинг (1–10)
    и информация о комментаторе. Комментатор — внешний ключ на User,
    поэтому информация о нём берётся из связанной записи.
    """

    COMMENT_TYPES = (
        ('impression', 'Впечатление'),
        ('service', 'Качество обслуживания'),
        ('other', 'Иное'),
    )

    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='тур',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='комментатор',
    )
    tour_date = models.DateField('дата тура')
    text = models.TextField('текст комментария')
    comment_type = models.CharField(
        'тип комментария',
        max_length=15,
        choices=COMMENT_TYPES,
        default='impression',
    )
    rating = models.PositiveIntegerField(
        'рейтинг',
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        help_text='Оценка от 1 до 10',
    )
    created_at = models.DateTimeField('создан', auto_now_add=True)

    class Meta:
        verbose_name = 'отзыв'
        verbose_name_plural = 'отзывы'
        ordering = ('-created_at',)

    def __str__(self):
        return f'{self.author} о {self.tour}: {self.rating}/10'
