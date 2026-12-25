from datetime import date
from django.db import models


class Country(models.Model):
    country_id = models.AutoField(primary_key=True)
    iso_code = models.CharField(max_length=2, unique=True, verbose_name="Код ISO")
    country_name = models.CharField(max_length=100, unique=True, verbose_name="Название страны")

    class Meta:
        db_table = "country"
        verbose_name = "Страна"
        verbose_name_plural = "Страны"

    def __str__(self):
        return f"{self.country_name} ({self.iso_code})"


class DocumentType(models.Model):
    doc_type_id = models.AutoField(primary_key=True)
    type_name = models.CharField(max_length=100, unique=True, verbose_name="Название документа")

    class Meta:
        db_table = "document_type"
        verbose_name = "Тип документа"
        verbose_name_plural = "Типы документов"

    def __str__(self):
        return self.type_name


class City(models.Model):
    city_id = models.AutoField(primary_key=True)
    city_name = models.CharField(max_length=100, verbose_name="Название города")
    country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        db_column="country_id",
        related_name="cities",
        verbose_name="Страна",
    )

    class Meta:
        db_table = "city"
        verbose_name = "Город"
        verbose_name_plural = "Города"

    def __str__(self):
        return f"{self.city_name} ({self.country.iso_code})"


class RoomType(models.Model):
    type_id = models.AutoField(primary_key=True)
    type_name = models.CharField(max_length=50, unique=True, verbose_name="Тип номера")
    capacity = models.PositiveSmallIntegerField(verbose_name="Вместимость")
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Стоимость в сутки")

    class Meta:
        db_table = "room_type"
        verbose_name = "Тип номера"
        verbose_name_plural = "Типы номеров"

    def __str__(self):
        return f"{self.type_name} ({self.price_per_day} руб./сут.)"


class HotelFloor(models.Model):
    floor_id = models.AutoField(primary_key=True)
    floor_number = models.PositiveSmallIntegerField(unique=True, verbose_name="Номер этажа")

    class Meta:
        db_table = "hotel_floor"
        verbose_name = "Этаж"
        verbose_name_plural = "Этажи"
        ordering = ["floor_number"]

    def __str__(self):
        return f"Этаж {self.floor_number}"


class Room(models.Model):
    room_id = models.AutoField(primary_key=True)
    room_number = models.CharField(max_length=10, unique=True, verbose_name="Номер комнаты")
    phone_number = models.CharField(max_length=20, unique=True, verbose_name="Телефон номера")
    floor = models.ForeignKey(HotelFloor,on_delete=models.PROTECT, db_column="floor_id", related_name="rooms", verbose_name="Этаж",)
    type = models.ForeignKey(RoomType, on_delete=models.PROTECT, db_column="type_id", related_name="rooms", verbose_name="Тип номера")

    class Meta:
        db_table = "room"
        verbose_name = "Номер"
        verbose_name_plural = "Номера"
        ordering = ["room_number"]

    @property
    def is_free(self):
        return not self.stays.filter(check_out_date__isnull=True).exists()

    def __str__(self):
        return f"№{self.room_number} ({self.type.type_name})"


class Client(models.Model):
    client_id = models.AutoField(primary_key=True)
    doc_type = models.ForeignKey(
        DocumentType,
        on_delete=models.PROTECT,
        db_column="doc_type_id",
        related_name="clients",
        verbose_name="Тип документа",
    )
    doc_series = models.CharField(max_length=20, blank=True, null=True, verbose_name="Серия документа")
    doc_number = models.CharField(max_length=30, verbose_name="Номер документа")
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    middle_name = models.CharField(max_length=50, blank=True, null=True, verbose_name="Отчество")
    birth_date = models.DateField(verbose_name="Дата рождения")
    citizenship = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        db_column="citizenship_id",
        related_name="citizens",
        verbose_name="Гражданство",
    )
    city = models.ForeignKey(
        City,
        on_delete=models.PROTECT,
        db_column="city_id",
        related_name="clients",
        verbose_name="Город прибытия",
    )
    phone = models.CharField(
        max_length=20, blank=True, null=True, verbose_name="Телефон"
    )
    email = models.EmailField(blank=True, null=True, verbose_name="Email")

    class Meta:
        db_table = "client"
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.doc_number})"


class Stay(models.Model):
    stay_id = models.AutoField(primary_key=True)
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        db_column="client_id",
        related_name="stays",
        verbose_name="Клиент",
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        db_column="room_id",
        related_name="stays",
        verbose_name="Выделенный номер",
    )
    check_in_date = models.DateField(verbose_name="Дата поселения")
    check_out_date = models.DateField(
        blank=True, null=True, verbose_name="Дата выселения"
    )

    class Meta:
        db_table = "stay"
        verbose_name = "Проживание"
        verbose_name_plural = "Проживания"
        ordering = ["-check_in_date"]

    @property
    def total_days(self):
        end = self.check_out_date or date.today()
        return max((end - self.check_in_date).days, 1)

    @property
    def total_cost(self):
        return self.total_days * self.room.type.price_per_day

    def __str__(self):
        return f"{self.client.last_name} — комн. №{self.room.room_number} (с {self.check_in_date})"


class Employee(models.Model):
    employee_id = models.AutoField(primary_key=True)
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    middle_name = models.CharField(max_length=50, blank=True, null=True, verbose_name="Отчество")

    class Meta:
        db_table = "employee"
        verbose_name = "Служащий"
        verbose_name_plural = "Служащие"
        ordering = ["last_name", "first_name"]

    @property
    def is_employed(self):
        return self.employments.filter(dismissal_date__isnull=True).exists()

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Employment(models.Model):
    employment_id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        db_column="employee_id",
        related_name="employments",
        verbose_name="Служащий",
    )
    hire_date = models.DateField(verbose_name="Дата приема на работу")
    dismissal_date = models.DateField(blank=True, null=True, verbose_name="Дата увольнения")

    class Meta:
        db_table = "employment"
        verbose_name = "Занятость"
        verbose_name_plural = "Занятость"
        ordering = ["-hire_date"]

    def __str__(self):
        status = (
            "работает"
            if not self.dismissal_date
            else f"уволен {self.dismissal_date}"
        )
        return f"{self.employee} ({status})"


class CleaningSchedule(models.Model):
    DAYS = (
        (1, "Понедельник"),
        (2, "Вторник"),
        (3, "Среда"),
        (4, "Четверг"),
        (5, "Пятница"),
        (6, "Суббота"),
        (7, "Воскресенье"),
    )
    schedule_id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        db_column="employee_id",
        related_name="schedules",
        verbose_name="Служащий",
    )
    floor = models.ForeignKey(
        HotelFloor,
        on_delete=models.CASCADE,
        db_column="floor_id",
        related_name="schedules",
        verbose_name="Этаж уборки",
    )
    day_of_week = models.PositiveSmallIntegerField(
        choices=DAYS, verbose_name="День недели"
    )

    class Meta:
        db_table = "cleaning_schedule"
        verbose_name = "График уборки"
        verbose_name_plural = "Графики уборки"
        constraints = [
            models.UniqueConstraint(fields=["employee", "day_of_week"], name="unique_emp_day"),
            models.UniqueConstraint(fields=["floor", "day_of_week"], name="unique_floor_day"),
        ]

    def __str__(self):
        return f"{self.get_day_of_week_display()} — Этаж {self.floor.floor_number} ({self.employee.last_name})"