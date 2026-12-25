from django.db import models
from django.utils import timezone


class Client(models.Model):
    name = models.CharField(max_length=160)
    contact_person = models.CharField(max_length=120)
    phone = models.CharField(max_length=32)
    email = models.EmailField(max_length=254)

    class Meta:
        db_table = "clients"

    def __str__(self):
        return self.name


class Employee(models.Model):
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    phone = models.CharField(max_length=32)
    email = models.EmailField(max_length=254)

    class Meta:
        db_table = "employees"

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class ServiceType(models.Model):
    name = models.CharField(max_length=120, unique=True)

    class Meta:
        db_table = "service_types"

    def __str__(self):
        return self.name


class Service(models.Model):
    service_type = models.ForeignKey(
        ServiceType,
        on_delete=models.PROTECT,
        related_name="services",
    )
    code = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=160)
    unit = models.CharField(max_length=24)
    list_price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = "services"

    def __str__(self):
        return self.name


class Material(models.Model):
    name = models.CharField(max_length=120)

    class Meta:
        db_table = "materials"

    def __str__(self):
        return self.name


class Application(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новая"
        APPROVED = "approved", "Согласована"
        AWAITING_PAYMENT = "awaiting_payment", "Ожидает оплаты"
        COMPLETED = "completed", "Выполнена"
        CANCELLED = "cancelled", "Отменена"

    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="applications",
    )
    created_on = models.DateField(default=timezone.localdate)
    agreed_on = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )

    class Meta:
        db_table = "applications"


class ApplicationItem(models.Model):
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="items",
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="application_items",
    )
    employee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        related_name="application_items",
    )
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    materials = models.ManyToManyField(
        Material,
        through="ItemMaterial",
        related_name="application_items",
        blank=True,
    )

    class Meta:
        db_table = "application_items"


class ItemMaterial(models.Model):
    application_item = models.ForeignKey(
        ApplicationItem,
        on_delete=models.CASCADE,
    )
    material = models.ForeignKey(Material, on_delete=models.PROTECT)

    class Meta:
        db_table = "item_materials"
        constraints = [
            models.UniqueConstraint(
                fields=["application_item", "material"],
                name="unique_material_per_item",
            ),
        ]


class PaymentOrder(models.Model):
    class Status(models.TextChoices):
        ISSUED = "issued", "Выставлено"
        PAID = "paid", "Оплачено"
        CANCELLED = "cancelled", "Отменено"

    application = models.OneToOneField(
        Application,
        on_delete=models.PROTECT,
        related_name="payment_order",
    )
    number = models.CharField(max_length=32, unique=True)
    issued_on = models.DateField(default=timezone.localdate)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    paid_on = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ISSUED,
    )

    class Meta:
        db_table = "payment_orders"
