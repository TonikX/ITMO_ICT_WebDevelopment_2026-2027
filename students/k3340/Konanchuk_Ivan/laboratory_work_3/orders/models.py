from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile", verbose_name="Пользователь",
    )
    phone = models.CharField("Телефон", max_length=32, blank=True, default="")
    telegram = models.CharField("Telegram", max_length=64, blank=True, default="")
    bio = models.TextField("О себе", max_length=500, blank=True, default="")
    avatar_url = models.URLField("Ссылка на аватар", max_length=300, blank=True, default="")

    class Meta:
        verbose_name = "Профиль пользователя"
        verbose_name_plural = "Профили пользователей"

    def __str__(self):
        return f"Профиль {self.user.username}"


class Material(models.Model):
    name = models.CharField("Название", max_length=80, unique=True)

    class Meta:
        verbose_name = "Материал"
        verbose_name_plural = "Материалы"
        ordering = ["name"]
        constraints = [
            models.CheckConstraint(condition=Q(name__regex=r"\S"), name="material_name_not_blank"),
        ]

    def __str__(self):
        return self.name


class PartModel(models.Model):
    class FileFormat(models.TextChoices):
        STL = "STL", "STL"
        OBJ = "OBJ", "OBJ"
        THREE_MF = "3MF", "3MF"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="part_models", verbose_name="Владелец",
    )
    name = models.CharField("Название", max_length=150)
    file_format = models.CharField("Формат файла", max_length=16, choices=FileFormat.choices)
    file_url = models.CharField("Файл модели", max_length=300)
    width_mm = models.IntegerField("Ширина, мм", validators=[MinValueValidator(1)])
    depth_mm = models.IntegerField("Глубина, мм", validators=[MinValueValidator(1)])
    height_mm = models.IntegerField("Высота, мм", validators=[MinValueValidator(1)])
    layer_height_mm = models.DecimalField(
        "Толщина слоя, мм", max_digits=4, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01")), MaxValueValidator(Decimal("1.00"))],
    )
    infill_percent = models.IntegerField(
        "Заполнение, %", validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        verbose_name = "3D-модель"
        verbose_name_plural = "3D-модели"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=Q(name__regex=r"\S"), name="part_model_name_not_blank"),
            models.CheckConstraint(
                condition=Q(file_format__in=["STL", "OBJ", "3MF"]),
                name="part_model_file_format_valid",
            ),
            models.CheckConstraint(condition=Q(file_url__regex=r"\S"), name="part_model_file_url_not_blank"),
            models.CheckConstraint(condition=Q(width_mm__gt=0), name="part_model_width_positive"),
            models.CheckConstraint(condition=Q(depth_mm__gt=0), name="part_model_depth_positive"),
            models.CheckConstraint(condition=Q(height_mm__gt=0), name="part_model_height_positive"),
            models.CheckConstraint(
                condition=Q(layer_height_mm__gt=Decimal("0.00"), layer_height_mm__lte=Decimal("1.00")),
                name="part_model_layer_height_valid",
            ),
            models.CheckConstraint(
                condition=Q(infill_percent__gte=0, infill_percent__lte=100),
                name="part_model_infill_valid",
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.file_format})"


class Printer(models.Model):
    name = models.CharField("Название", max_length=80, unique=True)
    width_mm = models.IntegerField("Ширина, мм", validators=[MinValueValidator(1)])
    depth_mm = models.IntegerField("Глубина, мм", validators=[MinValueValidator(1)])
    height_mm = models.IntegerField("Высота, мм", validators=[MinValueValidator(1)])
    max_speed_mm_s = models.IntegerField("Максимальная скорость, мм/с", validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "Принтер"
        verbose_name_plural = "Принтеры"
        ordering = ["name"]
        constraints = [
            models.CheckConstraint(condition=Q(name__regex=r"\S"), name="printer_name_not_blank"),
            models.CheckConstraint(condition=Q(width_mm__gt=0), name="printer_width_positive"),
            models.CheckConstraint(condition=Q(depth_mm__gt=0), name="printer_depth_positive"),
            models.CheckConstraint(condition=Q(height_mm__gt=0), name="printer_height_positive"),
            models.CheckConstraint(condition=Q(max_speed_mm_s__gt=0), name="printer_speed_positive"),
        ]

    def __str__(self):
        return self.name


class PrintOrder(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новый"
        IN_PROGRESS = "in_progress", "В работе"
        COMPLETED = "completed", "Завершён"

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="client_orders", verbose_name="Клиент",
    )
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="operator_orders",
        null=True, blank=True, verbose_name="Оператор",
    )
    status = models.CharField("Статус", max_length=16, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField("Время создания", default=timezone.now)
    completed_at = models.DateTimeField("Время завершения", null=True, blank=True)
    materials = models.ManyToManyField(
        Material, through="PrintOrderItem", related_name="orders", verbose_name="Материалы",
    )

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-created_at", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(status="new", operator__isnull=True, completed_at__isnull=True)
                    | Q(status="in_progress", operator__isnull=False, completed_at__isnull=True)
                    | Q(
                        status="completed", operator__isnull=False, completed_at__isnull=False,
                        completed_at__gte=F("created_at"),
                    )
                ),
                name="print_order_status_state_valid",
            ),
        ]

    def __str__(self):
        return f"Заказ №{self.pk}"


class PrintOrderItem(models.Model):
    order = models.ForeignKey(PrintOrder, on_delete=models.CASCADE, related_name="items", verbose_name="Заказ")
    part_model = models.ForeignKey(
        PartModel, on_delete=models.PROTECT, related_name="order_items", verbose_name="3D-модель",
    )
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="order_items", verbose_name="Материал")
    quantity = models.IntegerField("Количество", validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gt=0), name="item_quantity_positive"),
        ]

    def __str__(self):
        return f"{self.part_model.name} (заказ №{self.order_id})"


class PrintJob(models.Model):
    class Status(models.TextChoices):
        PRINTING = "printing", "Печатается"
        COMPLETED = "completed", "Завершён"
        CANCELLED = "cancelled", "Отменён"

    item = models.ForeignKey(
        PrintOrderItem, on_delete=models.PROTECT, related_name="jobs", verbose_name="Позиция заказа",
    )
    printer = models.ForeignKey(Printer, on_delete=models.PROTECT, related_name="jobs", verbose_name="Принтер")
    status = models.CharField("Статус", max_length=16, choices=Status.choices, default=Status.PRINTING)
    planned_qty = models.IntegerField("План, шт.", validators=[MinValueValidator(1)])
    estimated_duration_min = models.IntegerField("Оценка времени, мин", validators=[MinValueValidator(1)])
    started_at = models.DateTimeField("Время начала", default=timezone.now)
    finished_at = models.DateTimeField("Время окончания", null=True, blank=True)
    printed_qty = models.IntegerField("Число годных экземпляров", default=0, validators=[MinValueValidator(0)])

    class Meta:
        verbose_name = "Запуск печати"
        verbose_name_plural = "Запуски печати"
        ordering = ["started_at", "id"]
        constraints = [
            models.CheckConstraint(condition=Q(planned_qty__gt=0), name="job_planned_qty_positive"),
            models.CheckConstraint(condition=Q(estimated_duration_min__gt=0), name="job_estimated_duration_positive"),
            models.CheckConstraint(condition=Q(printed_qty__gte=0), name="job_printed_qty_nonnegative"),
            models.CheckConstraint(
                condition=(
                    Q(status="printing", finished_at__isnull=True, printed_qty=0)
                    | Q(
                        status__in=["completed", "cancelled"],
                        finished_at__isnull=False,
                        finished_at__gte=F("started_at"),
                    )
                ),
                name="job_status_state_valid",
            ),
            models.UniqueConstraint(
                fields=["printer"],
                condition=Q(status="printing"),
                name="unique_active_print_job_per_printer",
            ),
        ]

    def __str__(self):
        return f"Запуск №{self.pk} (позиция №{self.item_id})"
