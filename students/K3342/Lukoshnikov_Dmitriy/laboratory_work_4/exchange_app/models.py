from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal


class BrokerageOffice(models.Model):
    name = models.CharField(max_length=180)
    address = models.TextField()

    class Meta:
        db_table = 'brokerage_offices'

    def __str__(self):
        return self.name


class Broker(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='broker')
    office = models.ForeignKey(BrokerageOffice, on_delete=models.PROTECT, related_name='brokers')
    full_name = models.CharField(max_length=160)
    monthly_fee = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        db_table = 'brokers'

    def __str__(self):
        return self.full_name


class TradingSession(models.Model):
    STATUS_CHOICES = [('open', 'Открыта'), ('closed', 'Закрыта')]

    session_number = models.CharField(max_length=30)
    trading_on = models.DateField()
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='open')

    class Meta:
        db_table = 'trading_sessions'

    def __str__(self):
        return self.session_number


class ProductType(models.Model):
    name = models.CharField(max_length=160)
    description = models.TextField()

    class Meta:
        db_table = 'product_types'

    def __str__(self):
        return self.name


class MeasurementUnit(models.Model):
    name = models.CharField(max_length=80)
    symbol = models.CharField(max_length=16)

    class Meta:
        db_table = 'measurement_units'

    def __str__(self):
        return self.symbol


class Manufacturer(models.Model):
    name = models.CharField(max_length=180)
    inn = models.CharField(max_length=12)
    address = models.TextField()

    class Meta:
        db_table = 'manufacturers'

    def __str__(self):
        return self.name


class Product(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=160)
    type = models.ForeignKey(ProductType, on_delete=models.PROTECT, related_name='products')
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.PROTECT, related_name='products')
    unit = models.ForeignKey(MeasurementUnit, on_delete=models.PROTECT, related_name='products')
    produced_on = models.DateField()
    shelf_life_days = models.PositiveIntegerField()

    class Meta:
        db_table = 'products'

    def __str__(self):
        return f'{self.name} ({self.code})'


class Lot(models.Model):
    STATUS_CHOICES = [('offered', 'Выставлена'), ('sold', 'Продана')]

    lot_number = models.CharField(max_length=40)
    session = models.ForeignKey(TradingSession, on_delete=models.PROTECT, related_name='lots')
    broker = models.ForeignKey(Broker, on_delete=models.PROTECT, related_name='lots')
    prepayment = models.BooleanField(default=False)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='offered')
    products = models.ManyToManyField(Product, through='LotItem', related_name='lots')

    class Meta:
        db_table = 'lots'

    def __str__(self):
        return self.lot_number


class LotItem(models.Model):
    lot = models.ForeignKey(Lot, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='lot_items')
    quantity = models.DecimalField(max_digits=16, decimal_places=3, validators=[MinValueValidator(Decimal('0.001'))])
    unit_price = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        db_table = 'lot_items'

    def __str__(self):
        return f'{self.lot} - {self.product}'


class Deal(models.Model):
    contract_number = models.CharField(max_length=40)
    lot = models.OneToOneField(Lot, on_delete=models.PROTECT, related_name='deal')
    signed_on = models.DateField()
    shipped_on = models.DateField(null=True, blank=True)
    total_amount = models.DecimalField(max_digits=16, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        db_table = 'deals'

    def __str__(self):
        return self.contract_number


class OfficeContribution(models.Model):
    broker = models.ForeignKey(Broker, on_delete=models.PROTECT, related_name='contributions')
    office = models.ForeignKey(BrokerageOffice, on_delete=models.PROTECT, related_name='contributions')
    period_month = models.DateField()
    amount_due = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    paid_on = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'office_contributions'

    def __str__(self):
        return f'{self.broker} - {self.period_month}'


class BrokerPayment(models.Model):
    deal = models.OneToOneField(Deal, on_delete=models.CASCADE, related_name='broker_payment')
    amount = models.DecimalField(max_digits=16, decimal_places=2, validators=[MinValueValidator(0)])
    due_on = models.DateField(null=True, blank=True)
    paid_on = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'broker_payments'

    def __str__(self):
        return f'{self.deal} - {self.amount}'


class ManufacturerPayment(models.Model):
    deal = models.ForeignKey(Deal, on_delete=models.CASCADE, related_name='manufacturer_payments')
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.PROTECT, related_name='payments')
    amount = models.DecimalField(max_digits=16, decimal_places=2, validators=[MinValueValidator(0)])
    due_on = models.DateField(null=True, blank=True)
    paid_on = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'manufacturer_payments'

    def __str__(self):
        return f'{self.manufacturer} - {self.amount}'
