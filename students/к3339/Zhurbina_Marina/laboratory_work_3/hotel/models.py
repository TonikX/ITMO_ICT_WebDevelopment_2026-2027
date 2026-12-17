from django.db import models


class Room(models.Model):
    class Capacity(models.IntegerChoices):
        SINGLE = 1, "Одноместный"
        DOUBLE = 2, "Двухместный"
        TRIPLE = 3, "Трёхместный"

    room_number = models.CharField(
        max_length=16, unique=True, verbose_name="Номер комнаты"
    )
    capacity = models.IntegerField(choices=Capacity.choices, verbose_name="Вместительность")
    floor = models.IntegerField(verbose_name="Этаж")
    phone_number = models.CharField(max_length=20, verbose_name="Телефон в номере")
    price_per_night = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Цена за сутки"
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capacity__in=[1, 2, 3]),
                name="room_capacity_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(price_per_night__gte=0),
                name="room_price_non_negative",
            ),
        ]

    def __str__(self):
        return f"Номер {self.room_number} (этаж {self.floor})"


class Client(models.Model):
    passport_number = models.CharField(
        max_length=20, unique=True, verbose_name="Номер паспорта"
    )
    last_name = models.CharField(max_length=64, verbose_name="Фамилия")
    first_name = models.CharField(max_length=64, verbose_name="Имя")
    middle_name = models.CharField(
        max_length=64, null=True, blank=True, verbose_name="Отчество"
    )
    city = models.CharField(max_length=128, verbose_name="Город прибытия")

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.passport_number})"


class Stay(models.Model):
    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="stays",
        verbose_name="Клиент",
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name="stays",
        verbose_name="Номер",
    )
    settlement_date = models.DateField(verbose_name="Дата поселения")
    departure_date = models.DateField(
        null=True, blank=True, verbose_name="Дата выезда"
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(departure_date__isnull=True)
                | models.Q(departure_date__gte=models.F("settlement_date")),
                name="stay_departure_not_before_settlement",
            ),
        ]

    def __str__(self):
        return f"{self.client} в номере {self.room.room_number} с {self.settlement_date}"


class Employee(models.Model):
    last_name = models.CharField(max_length=64, verbose_name="Фамилия")
    first_name = models.CharField(max_length=64, verbose_name="Имя")
    middle_name = models.CharField(
        max_length=64, null=True, blank=True, verbose_name="Отчество"
    )
    hire_date = models.DateField(
        null=True, blank=True, verbose_name="Дата приёма на работу"
    )
    fire_date = models.DateField(
        null=True, blank=True, verbose_name="Дата увольнения"
    )

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class CleaningSchedule(models.Model):
    class Weekday(models.IntegerChoices):
        MONDAY = 1, "Понедельник"
        TUESDAY = 2, "Вторник"
        WEDNESDAY = 3, "Среда"
        THURSDAY = 4, "Четверг"
        FRIDAY = 5, "Пятница"
        SATURDAY = 6, "Суббота"
        SUNDAY = 7, "Воскресенье"

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name="cleaning_schedule",
        verbose_name="Служащий",
    )
    weekday = models.IntegerField(choices=Weekday.choices, verbose_name="День недели")
    floor = models.IntegerField(verbose_name="Убираемый этаж")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["employee", "weekday"],
                name="unique_employee_weekday",
            ),
        ]

    def __str__(self):
        return f"{self.employee}: {self.get_weekday_display()} — этаж {self.floor}"


class CleaningLog(models.Model):
    class Result(models.TextChoices):
        DONE = "done", "Выполнена"
        ATTENTION = "attention", "Требует внимания"
        ISSUE = "issue", "Замечание"

    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name="cleaning_logs",
        verbose_name="Номер",
    )
    employee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        related_name="cleaning_logs",
        verbose_name="Служащий",
    )
    cleaning_date = models.DateField(verbose_name="Дата уборки")
    result = models.CharField(max_length=16, choices=Result.choices, verbose_name="Результат")

    def __str__(self):
        return f"{self.room} — {self.cleaning_date} ({self.get_result_display()})"
