from django.db import models
from django.db.models import Q

class RoomType(models.Model):
    name = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Тип номера"
    )

    capacity = models.IntegerField(
        unique=True,
        verbose_name="Вместимость"
    )

    price_per_day = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Стоимость проживания за сутки"
    )

    class Meta:
        verbose_name = "Тип номера"
        verbose_name_plural = "Типы номеров"

        constraints = [
            models.CheckConstraint(
                check=Q(capacity__gte=1) & Q(capacity__lte=3),
                name="room_type_valid_capacity"
            ),
            models.CheckConstraint(
                check=Q(price_per_day__gt=0),
                name="room_type_positive_price"
            )
        ]

    def __str__(self):
        return self.name
    
class Floor(models.Model):
    number = models.IntegerField(
        unique=True,
        verbose_name="Номер этажа"
    )

    class Meta:
        verbose_name = "Этаж"
        verbose_name_plural = "Этажи"

    def __str__(self):
        return f"Этаж {self.number}"
    
class Room(models.Model):
    number = models.CharField(
        max_length=10,
        unique=True,
        verbose_name="Номер комнаты"
    )

    floor = models.ForeignKey(
        Floor,
        on_delete=models.PROTECT,
        related_name="rooms",
        verbose_name="Этаж"
    )

    room_type = models.ForeignKey(
        RoomType,
        on_delete=models.PROTECT,
        related_name="rooms",
        verbose_name="Тип номера"
    )

    phone = models.CharField(
        max_length=20,
        verbose_name="Телефон"
    )

    class Meta:
        verbose_name = "Номер"
        verbose_name_plural = "Номера"

    def __str__(self):
        return self.number
    
class Client(models.Model):
    passport_number = models.CharField(
        max_length=30,
        unique=True,
        verbose_name="Номер паспорта"
    )

    last_name = models.CharField(
        max_length=100,
        verbose_name="Фамилия"
    )

    first_name = models.CharField(
        max_length=100,
        verbose_name="Имя"
    )

    patronymic = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Отчество"
    )

    city = models.CharField(
        max_length=100,
        verbose_name="Город"
    )

    rooms = models.ManyToManyField(
        Room,
        through="Stay",
        related_name="clients",
        verbose_name="Номера"
    )

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"

    def __str__(self):
        return f"{self.last_name} {self.first_name}"
    
class Stay(models.Model):
    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="stays",
        verbose_name="Клиент"
    )

    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name="stays",
        verbose_name="Номер"
    )

    check_in = models.DateField(
        verbose_name="Дата заселения"
    )

    check_out = models.DateField(
        null=True,
        blank=True,
        verbose_name="Дата выселения"
    )

    class Meta:
        verbose_name = "Проживание"
        verbose_name_plural = "Проживания"

        constraints = [
            models.CheckConstraint(
                check=(
                    Q(check_out__isnull=True)
                    | Q(check_out__gt=models.F("check_in"))
                ),
                name="stay_valid_dates"
            )
        ]

    def __str__(self):
        return f"{self.client} — {self.room}"
    
class Employee(models.Model):
    last_name = models.CharField(
        max_length=100,
        verbose_name="Фамилия"
    )

    first_name = models.CharField(
        max_length=100,
        verbose_name="Имя"
    )

    patronymic = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Отчество"
    )

    hire_date = models.DateField(
        verbose_name="Дата приёма на работу"
    )

    dismissal_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Дата увольнения"
    )

    floors = models.ManyToManyField(
        Floor,
        through="CleaningSchedule",
        related_name="employees",
        verbose_name="Этажи"
    )

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"

        constraints = [
            models.CheckConstraint(
                check=(
                    Q(dismissal_date__isnull=True)
                    | Q(dismissal_date__gte=models.F("hire_date"))
                ),
                name="employee_valid_dates"
            )
        ]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"
    
class CleaningSchedule(models.Model):
    WEEKDAYS = (
        (1, "Понедельник"),
        (2, "Вторник"),
        (3, "Среда"),
        (4, "Четверг"),
        (5, "Пятница"),
        (6, "Суббота"),
        (7, "Воскресенье"),
    )

    employee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        related_name="cleaning_schedules",
        verbose_name="Сотрудник"
    )

    floor = models.ForeignKey(
        Floor,
        on_delete=models.PROTECT,
        related_name="cleaning_schedules",
        verbose_name="Этаж"
    )

    weekday = models.IntegerField(
        choices=WEEKDAYS,
        verbose_name="День недели"
    )

    valid_from = models.DateField(
        verbose_name="Дата начала действия"
    )

    valid_to = models.DateField(
        null=True,
        blank=True,
        verbose_name="Дата окончания действия"
    )

    class Meta:
        verbose_name = "График уборки"
        verbose_name_plural = "Графики уборки"

        constraints = [
            models.CheckConstraint(
                check=Q(weekday__gte=1) & Q(weekday__lte=7),
                name="cleaning_valid_weekday"
            ),
            models.CheckConstraint(
                check=(
                    Q(valid_to__isnull=True)
                    | Q(valid_to__gte=models.F("valid_from"))
                ),
                name="cleaning_valid_dates"
            )
        ]

    def __str__(self):
        return (
            f"{self.employee} — {self.floor} — "
            f"{self.get_weekday_display()}"
        )