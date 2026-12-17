from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from decimal import Decimal, ROUND_HALF_UP
from .models import Application, PaymentOrder


@transaction.atomic
def approve_application(application_id):
    application = Application.objects.select_for_update().get(pk=application_id)

    if application.status != Application.Status.NEW:
        raise ValidationError("Согласовать можно только новую заявку.")

    if not application.items.exists():
        raise ValidationError("Добавьте хотя бы одну позицию в заявку.")

    application.status = Application.Status.APPROVED
    application.agreed_on = timezone.localdate()
    application.save(update_fields=["status", "agreed_on"])

    return application


@transaction.atomic
def issue_payment_order(application_id):
    application = Application.objects.select_for_update().get(pk=application_id)

    if application.status != Application.Status.APPROVED:
        raise ValidationError(
            "Выставить платёжное поручение можно только по согласованной заявке."
        )

    items = list(application.items.all())
    if not items:
        raise ValidationError("В заявке должна быть хотя бы одна позиция.")

    amount = sum(item.quantity * item.unit_price for item in items)
    amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    payment_order = PaymentOrder(
        application=application,
        number=f"PP-{application.id}",
        amount=amount,
    )
    payment_order.full_clean()
    payment_order.save()

    application.status = Application.Status.AWAITING_PAYMENT
    application.save(update_fields=["status"])

    return payment_order


@transaction.atomic
def confirm_payment(application_id):
    application = Application.objects.select_for_update().get(pk=application_id)

    if application.status != Application.Status.AWAITING_PAYMENT:
        raise ValidationError(
            "Подтвердить оплату можно только для заявки, ожидающей оплаты."
        )

    payment_order = (
        PaymentOrder.objects.select_for_update()
        .filter(
            application=application,
        )
        .first()
    )

    if payment_order is None or payment_order.status != PaymentOrder.Status.ISSUED:
        raise ValidationError("Для заявки требуется выставленное платёжное поручение.")

    payment_order.status = PaymentOrder.Status.PAID
    payment_order.paid_on = timezone.localdate()
    payment_order.save(update_fields=["status", "paid_on"])

    application.status = Application.Status.COMPLETED
    application.save(update_fields=["status"])

    return payment_order


@transaction.atomic
def cancel_application(application_id):
    application = Application.objects.select_for_update().get(pk=application_id)

    allowed_statuses = (
        Application.Status.NEW,
        Application.Status.APPROVED,
        Application.Status.AWAITING_PAYMENT,
    )
    if application.status not in allowed_statuses:
        raise ValidationError("Отменить можно только активную заявку до оплаты.")

    if application.status == Application.Status.AWAITING_PAYMENT:
        payment_order = (
            PaymentOrder.objects.select_for_update()
            .filter(
                application=application,
            )
            .first()
        )

        if payment_order is None or payment_order.status != PaymentOrder.Status.ISSUED:
            raise ValidationError(
                "Для заявки требуется выставленное платёжное поручение."
            )

        payment_order.status = PaymentOrder.Status.CANCELLED
        payment_order.save(update_fields=["status"])

    application.status = Application.Status.CANCELLED
    application.save(update_fields=["status"])

    return application
