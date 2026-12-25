from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Office(models.Model):
    office_name = models.CharField(max_length=150)


class Broker(models.Model):
    office = models.ForeignKey(Office, on_delete=models.PROTECT, related_name="brokers")
    full_name = models.CharField(max_length=200)
    monthly_office_fee = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )


class Manufacturer(models.Model):
    manufacturer_name = models.CharField(max_length=150)


class Product(models.Model):
    manufacturer = models.ForeignKey(
        Manufacturer, on_delete=models.PROTECT, related_name="products"
    )
    product_code = models.CharField(max_length=50, unique=True)
    product_name = models.CharField(max_length=150)
    produced_on = models.DateField()
    shelf_life_days = models.PositiveIntegerField()
    unit_of_measure = models.CharField(max_length=20)


class TradeSession(models.Model):
    started_at = models.DateTimeField()


class Lot(models.Model):
    trade_session = models.ForeignKey(
        TradeSession, on_delete=models.PROTECT, related_name="lots"
    )
    broker = models.ForeignKey(Broker, on_delete=models.PROTECT, related_name="lots")
    lot_number = models.CharField(max_length=50, unique=True)
    offered_on = models.DateField()
    contract_signed_on = models.DateField(null=True, blank=True)
    shipped_on = models.DateField(null=True, blank=True)
    is_prepaid = models.BooleanField()
    products = models.ManyToManyField(Product, through="LotItem", related_name="lots")


class LotItem(models.Model):
    lot = models.ForeignKey(Lot, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="items")
    quantity = models.DecimalField(
        max_digits=12, decimal_places=3, validators=[MinValueValidator(Decimal("0.001"))]
    )
    unit_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["lot", "product"], name="unique_lot_product")
        ]
