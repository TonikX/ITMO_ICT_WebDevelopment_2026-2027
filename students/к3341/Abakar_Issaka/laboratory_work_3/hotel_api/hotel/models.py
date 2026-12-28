from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q


class RoomType(models.Model):
    """Тип номера: одноместный, двухместный, трёхместный"""

    class Kind(models.TextChoices):
        SINGLE = 'single', 'Одноместный'
        DOUBLE = 'double', 'Двухместный'
        TRIPLE = 'triple', 'Трёхместный'

    name = models.CharField('Тип', max_length=20, choices=Kind.choices, unique=True)
    places = models.PositiveSmallIntegerField(
        'Количество мест',
        validators=[MinValueValidator(1), MaxValueValidator(3)],
    )
    price_per_day = models.DecimalField(
        'Цена за сутки', max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )

    def __str__(self):
        return self.get_name_display()


class Floor(models.Model):
    """Этаж (отдельная таблица, как просил преподаватель)"""
    number = models.PositiveSmallIntegerField('Номер этажа', unique=True)

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f'Этаж {self.number}'


class Room(models.Model):
    """Номер гостиницы"""
    number = models.CharField('Номер комнаты', max_length=10, unique=True)
    phone = models.CharField('Телефон', max_length=20)
    floor = models.ForeignKey(Floor, on_delete=models.PROTECT, related_name='rooms')
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name='rooms')

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f'Номер {self.number}'


class Client(models.Model):
    """Клиент гостиницы"""
    passport_number = models.CharField('Номер паспорта', max_length=20, unique=True)
    last_name = models.CharField('Фамилия', max_length=50)
    first_name = models.CharField('Имя', max_length=50)
    patronymic = models.CharField('Отчество', max_length=50, blank=True)
    city = models.CharField('Город', max_length=100)

    def __str__(self):
        return f'{self.last_name} {self.first_name}'


class Stay(models.Model):
    """Проживание клиента в номере (заселение и выселение)"""
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='stays')
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name='stays')
    check_in = models.DateField('Дата заселения')
    check_out = models.DateField('Дата выселения', null=True, blank=True)

    class Meta:
        ordering = ['-check_in']
        constraints = [
            models.CheckConstraint(
                condition=Q(check_out__isnull=True) | Q(check_out__gte=F('check_in')),
                name='stay_checkout_after_checkin',
            ),
        ]

    def __str__(self):
        return f'{self.client} — {self.room} ({self.check_in})'


class Employee(models.Model):
    """Сотрудник гостиницы (уборщик)"""
    last_name = models.CharField('Фамилия', max_length=50)
    first_name = models.CharField('Имя', max_length=50)
    patronymic = models.CharField('Отчество', max_length=50, blank=True)
    hired_at = models.DateField('Дата приёма')
    fired_at = models.DateField('Дата увольнения', null=True, blank=True)

    def __str__(self):
        return f'{self.last_name} {self.first_name}'


class CleaningSchedule(models.Model):
    """График уборки: какой сотрудник в какой день недели убирает какой этаж"""

    class Weekday(models.IntegerChoices):
        MONDAY = 0, 'Понедельник'
        TUESDAY = 1, 'Вторник'
        WEDNESDAY = 2, 'Среда'
        THURSDAY = 3, 'Четверг'
        FRIDAY = 4, 'Пятница'
        SATURDAY = 5, 'Суббота'
        SUNDAY = 6, 'Воскресенье'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='schedule')
    floor = models.ForeignKey(Floor, on_delete=models.PROTECT, related_name='cleaning')
    weekday = models.IntegerField('День недели', choices=Weekday.choices)

    class Meta:
        constraints = [
            # один сотрудник — один этаж в конкретный день недели
            models.UniqueConstraint(fields=['employee', 'weekday'], name='one_floor_per_day'),
        ]

    def __str__(self):
        return f'{self.employee} — {self.get_weekday_display()} — {self.floor}'