"""Модели практических работ 2.1–2.3.

Предметная область: автовладельцы и их автомобили.

Покрытые темы практик:
    2.1 — модели, типы полей, choices, ForeignKey, M2M через through, миграции;
    2.3 — расширение пользователя через AbstractUser.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Расширенная модель пользователя (практика 2.3).

    «Владелец автомобиля» становится пользователем: к стандартным полям
    добавлены номер паспорта, домашний адрес и национальность.
    """

    passport_number = models.CharField('номер паспорта', max_length=20, blank=True)
    home_address = models.CharField('домашний адрес', max_length=255, blank=True)
    nationality = models.CharField('национальность', max_length=60, blank=True)

    class Meta:
        verbose_name = 'пользователь'
        verbose_name_plural = 'пользователи'

    def __str__(self):
        return self.get_full_name() or self.username


class CarOwner(models.Model):
    """Владелец автомобиля (практика 2.1).

    ВНИМАНИЕ: по заданию практики 2.3 владелец должен быть пользователем.
    Здесь оставлена отдельная модель, чтобы показать разницу, но связь
    с User реализована через OneToOneField в поле user.
    """

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='owner_profile',
        verbose_name='пользователь',
    )
    first_name = models.CharField('имя', max_length=50)
    last_name = models.CharField('фамилия', max_length=50)
    birth_date = models.DateField('дата рождения', null=True, blank=True)
    passport_number = models.CharField('номер паспорта', max_length=20, default='')
    home_address = models.CharField('домашний адрес', max_length=255, default='')
    nationality = models.CharField('национальность', max_length=60, default='')

    class Meta:
        verbose_name = 'владелец автомобиля'
        verbose_name_plural = 'владельцы автомобилей'
        ordering = ('last_name', 'first_name')

    def __str__(self):
        return f'{self.last_name} {self.first_name}'


class DriverLicense(models.Model):
    """Водительское удостоверение владельца (практика 3.1)."""

    owner = models.OneToOneField(
        CarOwner,
        on_delete=models.CASCADE,
        related_name='license',
        verbose_name='владелец',
    )
    number = models.CharField('номер удостоверения', max_length=20, unique=True)
    category = models.CharField('категория', max_length=5, default='B')
    issue_date = models.DateField('дата выдачи')

    class Meta:
        verbose_name = 'водительское удостоверение'
        verbose_name_plural = 'водительские удостоверения'
        ordering = ('-issue_date',)

    def __str__(self):
        return f'{self.owner} — {self.number}'


class Car(models.Model):
    """Автомобиль (практика 2.1).

    Связь с владельцами — «многие ко многим» через ассоциативную сущность
    Ownership, потому что у владения есть собственные атрибуты
    (дата начала и дата окончания).
    """

    BRAND_CHOICES = (
        ('toyota', 'Toyota'),
        ('bmw', 'BMW'),
        ('lada', 'Lada'),
        ('kia', 'Kia'),
        ('ford', 'Ford'),
    )

    COLOR_CHOICES = (
        ('red', 'Красный'),
        ('white', 'Белый'),
        ('black', 'Чёрный'),
        ('blue', 'Синий'),
        ('grey', 'Серый'),
    )

    brand = models.CharField('марка', max_length=10, choices=BRAND_CHOICES)
    model_name = models.CharField('модель', max_length=50)
    color = models.CharField(
        'цвет', max_length=10, choices=COLOR_CHOICES, default='white',
    )
    state_number = models.CharField('госномер', max_length=12, unique=True)
    year = models.PositiveIntegerField('год выпуска')
    owners = models.ManyToManyField(
        CarOwner,
        through='Ownership',
        related_name='cars',
        verbose_name='владельцы',
    )

    class Meta:
        verbose_name = 'автомобиль'
        verbose_name_plural = 'автомобили'
        ordering = ('brand', 'model_name')

    def __str__(self):
        return f'{self.get_brand_display()} {self.model_name} ({self.state_number})'


class Ownership(models.Model):
    """Ассоциативная сущность между автомобилем и владельцем (практика 2.2).

    Хранит период владения: дату начала и (необязательно) дату окончания.
    """

    owner = models.ForeignKey(
        CarOwner,
        on_delete=models.CASCADE,
        related_name='ownerships',
        verbose_name='владелец',
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name='ownerships',
        verbose_name='автомобиль',
    )
    start_date = models.DateField('дата начала владения')
    end_date = models.DateField('дата окончания владения', null=True, blank=True)

    class Meta:
        verbose_name = 'владение'
        verbose_name_plural = 'владения'
        ordering = ('-start_date',)

    def __str__(self):
        return f'{self.owner} — {self.car} с {self.start_date}'
