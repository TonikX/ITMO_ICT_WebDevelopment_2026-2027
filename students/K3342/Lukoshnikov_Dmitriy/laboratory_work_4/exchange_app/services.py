from decimal import Decimal, ROUND_HALF_UP
from django.db import transaction
from rest_framework.exceptions import ValidationError
from .models import Lot, Deal, BrokerPayment, ManufacturerPayment, Broker, OfficeContribution

@transaction.atomic
def create_deal(lot, contract_number, signed_on, shipped_on=None):
    lot = Lot.objects.select_for_update().get(pk=lot.pk)

    if lot.status == 'sold' or Deal.objects.filter(lot=lot).exists():
        raise ValidationError('Партия уже продана')

    if not lot.items.exists():
        raise ValidationError('Партия не содержит товаров')

    if signed_on < lot.session.trading_on:
        raise ValidationError('Дата договора не может быть раньше даты торгов')

    if shipped_on and shipped_on < signed_on:
        raise ValidationError('Дата отгрузки не может быть раньше даты договора')

    amounts = {}

    for item in lot.items.select_related('product'):
        manufacturer_id = item.product.manufacturer_id
        amount = (item.quantity * item.unit_price).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        amounts[manufacturer_id] = amounts.get(manufacturer_id, Decimal('0')) + amount

    total = sum(amounts.values(), Decimal('0'))
    payment_date = signed_on if lot.prepayment else shipped_on

    deal = Deal.objects.create(lot=lot, contract_number=contract_number, signed_on=signed_on, shipped_on=shipped_on, total_amount=total)

    commission = (total * Decimal('0.10')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    BrokerPayment.objects.create(deal=deal, amount=commission, due_on=payment_date, paid_on=payment_date)

    for manufacturer_id, amount in amounts.items():
        ManufacturerPayment.objects.create(deal=deal, manufacturer_id=manufacturer_id, amount=amount, due_on=payment_date, paid_on=payment_date)

    lot.status = 'sold'
    lot.save(update_fields=['status'])

    return deal


@transaction.atomic
def ship_deal(deal, shipped_on):
    deal = Deal.objects.select_for_update().get(pk=deal.pk)

    if deal.shipped_on:
        raise ValidationError('Партия уже отгружена')

    if shipped_on < deal.signed_on:
        raise ValidationError('Дата отгрузки не может быть раньше даты договора')

    deal.shipped_on = shipped_on
    deal.save(update_fields=['shipped_on'])

    if not deal.lot.prepayment:
        BrokerPayment.objects.filter(deal=deal).update(due_on=shipped_on, paid_on=shipped_on)
        ManufacturerPayment.objects.filter(deal=deal).update(due_on=shipped_on, paid_on=shipped_on)

    return deal




@transaction.atomic
def create_contribution(broker, period_month):
    broker = Broker.objects.select_for_update().get(pk=broker.pk)

    if period_month.day != 1:
        raise ValidationError('Необходимо указать первый день месяца')

    if OfficeContribution.objects.filter(broker=broker, period_month=period_month).exists():
        raise ValidationError('Взнос за этот месяц уже начислен')

    return OfficeContribution.objects.create(broker=broker, office=broker.office, period_month=period_month, amount_due=broker.monthly_fee)


@transaction.atomic
def pay_contribution(contribution, paid_on):
    contribution = OfficeContribution.objects.select_for_update().get(pk=contribution.pk)

    if contribution.paid_on:
        raise ValidationError('Взнос уже оплачен')

    if paid_on.year != contribution.period_month.year or paid_on.month != contribution.period_month.month:
        raise ValidationError('Дата оплаты должна относиться к месяцу начисления')

    contribution.paid_on = paid_on
    contribution.save(update_fields=['paid_on'])

    return contribution


