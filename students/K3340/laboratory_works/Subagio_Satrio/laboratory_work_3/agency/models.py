"""Модели предметной области «Рекламное агентство».

Схема соответствует ERD варианта 8: клиенты, исполнители, заказы,
позиции заказов, платёжные поручения, услуги, типы услуг, единицы
измерения и материалы.
"""

from datetime import date
from decimal import Decimal

from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models


class User(AbstractUser):
    """Пользователь системы с дополнительными полями phone и role."""

    ROLE_CHOICES = (
        ('admin', 'Администратор'),
        ('manager', 'Менеджер'),
        ('executor', 'Исполнитель'),
        ('client', 'Клиент'),
    )

    phone = models.CharField('Телефон', max_length=20, blank=True)
    role = models.CharField(
        'Роль', max_length=20, choices=ROLE_CHOICES, default='manager',
    )

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.get_full_name() or self.username


class Client(models.Model):
    """Рекламодатель (заказчик)."""

    company_name = models.CharField('Компания', max_length=255)
    contact_person = models.CharField('Контактное лицо', max_length=255)
    phone = models.CharField('Телефон', max_length=20)
    email = models.EmailField('Email')
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        ordering = ('company_name',)

    def __str__(self):
        return self.company_name


class Executor(models.Model):
    """Сотрудник агентства, выполняющий работы."""

    last_name = models.CharField('Фамилия', max_length=100)
    first_name = models.CharField('Имя', max_length=100)
    patronymic = models.CharField('Отчество', max_length=100, blank=True)
    position = models.CharField('Должность', max_length=100)
    phone = models.CharField('Телефон', max_length=20)
    email = models.EmailField('Email')
    is_active = models.BooleanField('Работает', default=True)

    class Meta:
        verbose_name = 'Исполнитель'
        verbose_name_plural = 'Исполнители'
        ordering = ('last_name', 'first_name')

    def __str__(self):
        return f'{self.last_name} {self.first_name}'


class ServiceType(models.Model):
    """Вид рекламных услуг."""

    name = models.CharField('Название', max_length=150, unique=True)

    class Meta:
        verbose_name = 'Вид услуги'
        verbose_name_plural = 'Виды услуг'
        ordering = ('name',)

    def __str__(self):
        return self.name


class Unit(models.Model):
    """Единица измерения услуги."""

    name = models.CharField('Название', max_length=50, unique=True)
    short_name = models.CharField('Сокращение', max_length=10, unique=True)

    class Meta:
        verbose_name = 'Единица измерения'
        verbose_name_plural = 'Единицы измерения'
        ordering = ('name',)

    def __str__(self):
        return self.short_name


class Material(models.Model):
    """Материал, необходимый для выполнения услуги."""

    name = models.CharField('Название', max_length=150, unique=True)

    class Meta:
        verbose_name = 'Материал'
        verbose_name_plural = 'Материалы'
        ordering = ('name',)

    def __str__(self):
        return self.name


class Service(models.Model):
    """Услуга из прайс-листа агентства."""

    code = models.CharField('Код', max_length=20, unique=True)
    name = models.CharField('Название', max_length=255)
    service_type = models.ForeignKey(
        ServiceType,
        on_delete=models.PROTECT,
        related_name='services',
        verbose_name='Вид услуги',
    )
    unit = models.ForeignKey(
        Unit,
        on_delete=models.PROTECT,
        related_name='services',
        verbose_name='Единица измерения',
    )
    price = models.DecimalField(
        'Цена',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    is_active = models.BooleanField('Активна', default=True)
    materials = models.ManyToManyField(
        Material,
        through='ServiceMaterial',
        related_name='services',
        verbose_name='Материалы',
    )

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'
        ordering = ('code',)

    def __str__(self):
        return f'{self.code} — {self.name}'


class ServiceMaterial(models.Model):
    """Ассоциативная таблица связи «услуга — материал»."""

    service = models.ForeignKey(
        Service, on_delete=models.CASCADE, verbose_name='Услуга',
    )
    material = models.ForeignKey(
        Material, on_delete=models.CASCADE, verbose_name='Материал',
    )

    class Meta:
        verbose_name = 'Материал услуги'
        verbose_name_plural = 'Материалы услуг'
        constraints = [
            models.UniqueConstraint(
                fields=('service', 'material'),
                name='unique_service_material',
            ),
        ]

    def __str__(self):
        return f'{self.service} / {self.material}'


class Order(models.Model):
    """Заявка клиента на рекламные услуги."""

    STATUS_CHOICES = (
        ('new', 'Новая'),
        ('concluded', 'Договор заключён'),
        ('in_progress', 'В работе'),
        ('completed', 'Выполнена'),
        ('cancelled', 'Отменена'),
    )

    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name='orders',
        verbose_name='Клиент',
    )
    order_date = models.DateField('Дата заявки', default=date.today)
    contract_date = models.DateField('Дата договора', null=True, blank=True)
    status = models.CharField(
        'Статус', max_length=20, choices=STATUS_CHOICES, default='new',
    )
    note = models.TextField('Примечание', blank=True)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ('-order_date',)
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(contract_date__isnull=True)
                    | models.Q(contract_date__gte=models.F('order_date'))
                ),
                name='order_contract_after_order_date',
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=[
                    'new', 'concluded', 'in_progress', 'completed', 'cancelled',
                ]),
                name='order_status_valid',
            ),
        ]

    def __str__(self):
        return f'Заказ №{self.pk} — {self.client}'

    @property
    def total_amount(self):
        return sum((item.subtotal for item in self.items.all()), 0)


class OrderItem(models.Model):
    """Позиция заказа: услуга, исполнитель, количество и цена."""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Заказ',
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name='order_items',
        verbose_name='Услуга',
    )
    executor = models.ForeignKey(
        Executor,
        on_delete=models.PROTECT,
        related_name='order_items',
        verbose_name='Исполнитель',
    )
    quantity = models.DecimalField(
        'Количество',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    unit_price = models.DecimalField(
        'Цена за единицу',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'
        constraints = [
            models.UniqueConstraint(
                fields=('order', 'service'),
                name='unique_order_service',
            ),
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0),
                name='order_item_quantity_positive',
            ),
        ]

    def __str__(self):
        return f'{self.service} × {self.quantity}'

    @property
    def subtotal(self):
        return self.quantity * self.unit_price


class PaymentOrder(models.Model):
    """Платёжное поручение по заказу."""

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name='payment',
        verbose_name='Заказ',
    )
    number = models.CharField('Номер', max_length=30, unique=True)
    issued_date = models.DateField('Дата выставления')
    amount = models.DecimalField(
        'Сумма',
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    paid_date = models.DateField('Дата оплаты', null=True, blank=True)

    class Meta:
        verbose_name = 'Платёжное поручение'
        verbose_name_plural = 'Платёжные поручения'
        ordering = ('-issued_date',)
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(paid_date__isnull=True)
                    | models.Q(paid_date__gte=models.F('issued_date'))
                ),
                name='payment_paid_after_issued',
            ),
        ]

    def __str__(self):
        return f'ПП №{self.number}'

    @property
    def is_paid(self):
        return self.paid_date is not None
