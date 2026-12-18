"""Модели пассажиров, заказов, билетов и дополнительных услуг"""

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q


class Passenger(models.Model):
    """Пассажир, на которого оформляются перевозочные документы"""

    passenger_id = models.BigAutoField(primary_key=True)
    full_name = models.CharField(max_length=180)
    age = models.PositiveIntegerField()

    class Meta:
        db_table = "passenger"


class PassengerPassport(models.Model):
    """Паспорт пассажира для оформления билета"""

    passport_id = models.BigAutoField(primary_key=True)
    passenger = models.ForeignKey(
        "Passenger", on_delete=models.PROTECT, related_name="passports"
    )
    series = models.CharField(max_length=20)
    number = models.CharField(max_length=30)
    issued_on = models.DateField()
    issued_by = models.CharField(max_length=200)

    class Meta:
        db_table = "passenger_passport"


class TicketOffice(models.Model):
    """Касса, в которой оформляют заказы"""

    office_number = models.CharField(max_length=24, primary_key=True)
    address = models.CharField(max_length=250)
    status = models.CharField(
        max_length=24, choices=[["open", "open"], ["closed", "closed"]], default="open"
    )

    class Meta:
        db_table = "ticket_office"


class BookingOrder(models.Model):
    """Заказ с датами бронирования и оплаты и стоимостью услуг"""

    order_id = models.BigAutoField(primary_key=True)
    office = models.ForeignKey(
        "TicketOffice", on_delete=models.PROTECT, db_column="office_number"
    )
    booked_at = models.DateTimeField()
    paid_at = models.DateTimeField(null=True, blank=True)
    payment_status = models.CharField(
        max_length=24,
        choices=[["pending", "pending"], ["paid", "paid"], ["refunded", "refunded"]],
        default="pending",
    )
    payment_method = models.CharField(max_length=40, blank=True)
    services_cost = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)], default=0
    )

    class Meta:
        db_table = "booking_order"


class Ticket(models.Model):
    """Билет на рейс с ценой, пассажирским документом и возможным местом"""

    ticket_id = models.BigAutoField(primary_key=True)
    order = models.ForeignKey(
        "BookingOrder", on_delete=models.PROTECT, related_name="tickets"
    )
    passenger_passport = models.ForeignKey(
        "PassengerPassport", on_delete=models.PROTECT
    )
    flight = models.ForeignKey(
        "Flight",
        on_delete=models.PROTECT,
        related_name="tickets",
        db_column="flight_number",
    )
    seat = models.OneToOneField(
        "FlightSeat",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="ticket",
    )
    discount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)], default=0
    )
    price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "ticket"
        constraints = [
            models.CheckConstraint(
                condition=Q(cancelled_at__isnull=True) | Q(seat__isnull=True),
                name="cancelled_ticket_without_seat",
            ),
        ]


class Service(models.Model):
    """Дополнительная услуга с тарифом и ограничением количества"""

    service_id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=120)
    description = models.TextField()
    max_quantity = models.PositiveIntegerField()
    conditions = models.TextField()
    base_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )

    class Meta:
        db_table = "service"


class TicketService(models.Model):
    """Количество единиц дополнительной услуги в билете"""

    pk = models.CompositePrimaryKey("ticket_id", "service_id")
    ticket = models.ForeignKey(
        "Ticket", on_delete=models.PROTECT, related_name="services"
    )
    service = models.ForeignKey("Service", on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    status = models.CharField(
        max_length=24,
        choices=[
            ["pending", "pending"],
            ["provided", "provided"],
            ["cancelled", "cancelled"],
        ],
        default="pending",
    )

    class Meta:
        db_table = "ticket_service"
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0), name="positive_service_quantity"
            ),
        ]
