from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Пользователь системы (администратор, диспетчер, сотрудник отдела кадров)."""

    ROLE_ADMIN = "admin"
    ROLE_DISPATCHER = "dispatcher"
    ROLE_HR = "hr"
    ROLE_CHOICES = [
        (ROLE_ADMIN, "Администратор"),
        (ROLE_DISPATCHER, "Диспетчер"),
        (ROLE_HR, "Специалист по кадрам"),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_DISPATCHER,
        verbose_name="Роль в системе",
    )
    phone = models.CharField(max_length=30, blank=True, verbose_name="Телефон")
    department = models.CharField(
        max_length=100, blank=True, default="Администрация аэропорта", verbose_name="Отдел"
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Airline(models.Model):
    """Компания-авиаперевозчик (в том числе компания-владелец аэропорта)."""

    name = models.CharField(max_length=150, unique=True, verbose_name="Название компании")
    iata_code = models.CharField(max_length=5, unique=True, verbose_name="Код IATA")
    is_owner = models.BooleanField(
        default=False,
        verbose_name="Является компанией-владельцем аэропорта",
    )
    country = models.CharField(max_length=100, default="Россия", verbose_name="Страна")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата регистрации")

    class Meta:
        verbose_name = "Авиакомпания"
        verbose_name_plural = "Авиакомпании"
        ordering = ["-is_owner", "name"]

    def __str__(self):
        owner_tag = " [Владелец]" if self.is_owner else ""
        return f"{self.name} ({self.iata_code}){owner_tag}"


class AircraftType(models.Model):
    """Тип (марка) воздушного судна."""

    name = models.CharField(max_length=100, unique=True, verbose_name="Марка / модель")
    manufacturer = models.CharField(max_length=100, verbose_name="Производитель")
    seats_count = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Базовое число мест",
    )
    cruise_speed_kmh = models.PositiveIntegerField(
        validators=[MinValueValidator(100)],
        verbose_name="Крейсерская скорость (км/ч)",
    )
    max_range_km = models.PositiveIntegerField(
        default=3000,
        validators=[MinValueValidator(100)],
        verbose_name="Максимальная дальность (км)",
    )

    class Meta:
        verbose_name = "Тип самолёта"
        verbose_name_plural = "Типы самолётов"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.seats_count} мест, {self.cruise_speed_kmh} км/ч)"


class Aircraft(models.Model):
    """Конкретный самолёт (борт), принадлежащий авиакомпании."""

    STATUS_IN_SERVICE = "in_service"
    STATUS_REPAIR = "repair"
    STATUS_DECOMMISSIONED = "decommissioned"
    STATUS_CHOICES = [
        (STATUS_IN_SERVICE, "В эксплуатации"),
        (STATUS_REPAIR, "В ремонте"),
        (STATUS_DECOMMISSIONED, "Списан"),
    ]

    tail_number = models.CharField(
        max_length=20, unique=True, verbose_name="Бортовой номер самолёта"
    )
    aircraft_type = models.ForeignKey(
        AircraftType,
        on_delete=models.PROTECT,
        related_name="aircrafts",
        verbose_name="Тип (марка) самолёта",
    )
    airline = models.ForeignKey(
        Airline,
        on_delete=models.CASCADE,
        related_name="aircrafts",
        verbose_name="Компания-авиаперевозчик",
    )
    seats_count = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        verbose_name="Число мест",
    )
    flight_speed_kmh = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(100)],
        verbose_name="Скорость полёта (км/ч)",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_IN_SERVICE,
        verbose_name="Техническое состояние",
    )

    class Meta:
        verbose_name = "Самолёт"
        verbose_name_plural = "Самолёты"
        ordering = ["tail_number"]

    def save(self, *args, **kwargs):
        if self.seats_count is None:
            self.seats_count = self.aircraft_type.seats_count
        if self.flight_speed_kmh is None:
            self.flight_speed_kmh = self.aircraft_type.cruise_speed_kmh
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.tail_number} ({self.aircraft_type.name} — {self.airline.iata_code})"


class Employee(models.Model):
    """Работник компании-владельца аэропорта или стороннего авиаперевозчика."""

    EDU_HIGHER = "higher"
    EDU_SECONDARY_SPECIAL = "secondary_special"
    EDU_SECONDARY = "secondary"
    EDUCATION_CHOICES = [
        (EDU_HIGHER, "Высшее"),
        (EDU_SECONDARY_SPECIAL, "Среднее специальное"),
        (EDU_SECONDARY, "Среднее"),
    ]

    POS_COMMANDER = "commander"
    POS_COPILOT = "copilot"
    POS_NAVIGATOR = "navigator"
    POS_STEWARD = "steward"
    POS_GROUND = "ground_staff"
    POSITION_CHOICES = [
        (POS_COMMANDER, "Командир корабля"),
        (POS_COPILOT, "Второй пилот"),
        (POS_NAVIGATOR, "Штурман"),
        (POS_STEWARD, "Стюард / стюардесса"),
        (POS_GROUND, "Наземный персонал"),
    ]

    full_name = models.CharField(max_length=200, verbose_name="ФИО")
    age = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(18), MaxValueValidator(80)],
        verbose_name="Возраст",
    )
    education = models.CharField(
        max_length=30,
        choices=EDUCATION_CHOICES,
        default=EDU_HIGHER,
        verbose_name="Образование",
    )
    experience_years = models.PositiveSmallIntegerField(
        default=0, verbose_name="Стаж работы (лет)"
    )
    passport_data = models.CharField(
        max_length=60, unique=True, verbose_name="Паспортные данные"
    )
    position = models.CharField(
        max_length=30,
        choices=POSITION_CHOICES,
        default=POS_STEWARD,
        verbose_name="Должность",
    )
    airline = models.ForeignKey(
        Airline,
        on_delete=models.CASCADE,
        related_name="employees",
        verbose_name="Компания-авиаперевозчик",
    )
    is_employed = models.BooleanField(default=True, verbose_name="В штате")
    hired_at = models.DateField(default=timezone.localdate, verbose_name="Дата приёма")
    fired_at = models.DateField(null=True, blank=True, verbose_name="Дата увольнения")

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ["full_name"]

    def fire(self, fire_date=None):
        """Уволить сотрудника."""
        self.is_employed = False
        self.fired_at = fire_date or timezone.localdate()
        self.save(update_fields=["is_employed", "fired_at"])

    def hire(self, hire_date=None):
        """Принять (восстановить) сотрудника на работу."""
        self.is_employed = True
        self.hired_at = hire_date or timezone.localdate()
        self.fired_at = None
        self.save(update_fields=["is_employed", "hired_at", "fired_at"])

    def __str__(self):
        status = "в штате" if self.is_employed else "уволен"
        return f"{self.full_name} ({self.get_position_display()}, {status})"


class Route(models.Model):
    """Маршрут перелёта (M2M с типами самолётов)."""

    code = models.CharField(max_length=20, unique=True, verbose_name="Код маршрута")
    departure_city = models.CharField(max_length=120, verbose_name="Пункт вылета")
    destination_city = models.CharField(max_length=120, verbose_name="Пункт назначения")
    distance_km = models.PositiveIntegerField(
        validators=[MinValueValidator(10)],
        verbose_name="Расстояние (км)",
    )
    allowed_aircraft_types = models.ManyToManyField(
        AircraftType,
        related_name="routes",
        verbose_name="Допустимые типы самолётов",
    )

    class Meta:
        verbose_name = "Маршрут"
        verbose_name_plural = "Маршруты"
        ordering = ["code"]

    def __str__(self):
        return f"{self.code}: {self.departure_city} -> {self.destination_city} ({self.distance_km} км)"


class Crew(models.Model):
    """Экипаж воздушного судна (M2M с сотрудниками через CrewMember)."""

    name = models.CharField(max_length=100, unique=True, verbose_name="Название / код экипажа")
    airline = models.ForeignKey(
        Airline,
        on_delete=models.CASCADE,
        related_name="crews",
        verbose_name="Авиакомпания",
    )
    members = models.ManyToManyField(
        Employee,
        through="CrewMember",
        related_name="crews",
        verbose_name="Члены экипажа",
    )
    formed_at = models.DateField(default=timezone.localdate, verbose_name="Дата формирования")

    class Meta:
        verbose_name = "Экипаж"
        verbose_name_plural = "Экипажи"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.airline.iata_code})"


class CrewMember(models.Model):
    """Участие сотрудника в экипаже и его роль в нём."""

    ROLE_COMMANDER = "commander"
    ROLE_COPILOT = "copilot"
    ROLE_NAVIGATOR = "navigator"
    ROLE_STEWARD = "steward"
    ROLE_CHOICES = [
        (ROLE_COMMANDER, "Командир корабля"),
        (ROLE_COPILOT, "Второй пилот"),
        (ROLE_NAVIGATOR, "Штурман"),
        (ROLE_STEWARD, "Стюард / стюардесса"),
    ]

    crew = models.ForeignKey(
        Crew,
        on_delete=models.CASCADE,
        related_name="crew_memberships",
        verbose_name="Экипаж",
    )
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name="crew_memberships",
        verbose_name="Сотрудник",
    )
    role_in_crew = models.CharField(
        max_length=20, choices=ROLE_CHOICES, verbose_name="Должность в экипаже"
    )

    class Meta:
        verbose_name = "Член экипажа"
        verbose_name_plural = "Члены экипажей"
        unique_together = ("crew", "employee")

    def __str__(self):
        return f"{self.crew.name}: {self.employee.full_name} ({self.get_role_in_crew_display()})"


class Flight(models.Model):
    """Авиарейс."""

    flight_number = models.CharField(max_length=20, verbose_name="Номер рейса")
    route = models.ForeignKey(
        Route,
        on_delete=models.PROTECT,
        related_name="flights",
        verbose_name="Маршрут",
    )
    aircraft = models.ForeignKey(
        Aircraft,
        on_delete=models.PROTECT,
        related_name="flights",
        verbose_name="Самолёт",
    )
    crew = models.ForeignKey(
        Crew,
        on_delete=models.PROTECT,
        related_name="flights",
        verbose_name="Экипаж",
    )
    departure_datetime = models.DateTimeField(verbose_name="Дата и время вылета")
    arrival_datetime = models.DateTimeField(verbose_name="Дата и время прилёта")
    tickets_sold = models.PositiveIntegerField(
        default=0, verbose_name="Количество проданных билетов"
    )
    admitted_members = models.ManyToManyField(
        Employee,
        through="CrewAdmission",
        related_name="admitted_flights",
        verbose_name="Допущенные к рейсу сотрудники",
    )

    class Meta:
        verbose_name = "Рейс"
        verbose_name_plural = "Рейсы"
        ordering = ["-departure_datetime"]

    def clean(self):
        errors = {}
        if self.arrival_datetime and self.departure_datetime:
            if self.arrival_datetime <= self.departure_datetime:
                errors["arrival_datetime"] = "Время прилёта должно быть позже времени вылета."
        if self.aircraft_id and self.tickets_sold is not None:
            total_seats = self.aircraft.seats_count or self.aircraft.aircraft_type.seats_count
            if self.tickets_sold > total_seats:
                errors["tickets_sold"] = (
                    f"Продано билетов ({self.tickets_sold}) больше вместимости борта ({total_seats})."
                )
        if errors:
            raise ValidationError(errors)

    @property
    def total_seats(self):
        return self.aircraft.seats_count or self.aircraft.aircraft_type.seats_count

    @property
    def available_seats(self):
        return max(0, self.total_seats - self.tickets_sold)

    @property
    def occupancy_percent(self):
        total = self.total_seats
        if not total:
            return 0.0
        return round((self.tickets_sold / total) * 100, 2)

    def __str__(self):
        return f"Рейс {self.flight_number} ({self.route.code})"


class TransitStop(models.Model):
    """Транзитная посадка рейса (связь 1:N к Flight)."""

    flight = models.ForeignKey(
        Flight,
        on_delete=models.CASCADE,
        related_name="transit_stops",
        verbose_name="Рейс",
    )
    stop_order = models.PositiveSmallIntegerField(default=1, verbose_name="Порядковый номер")
    city = models.CharField(max_length=120, verbose_name="Пункт транзитной посадки")
    arrival_datetime = models.DateTimeField(verbose_name="Время транзитной посадки")
    departure_datetime = models.DateTimeField(verbose_name="Время транзитного вылета")

    class Meta:
        verbose_name = "Транзитная посадка"
        verbose_name_plural = "Транзитные посадки"
        ordering = ["flight", "stop_order"]

    def __str__(self):
        return f"{self.flight.flight_number} — посадка #{self.stop_order} ({self.city})"


class CrewAdmission(models.Model):
    """Допуск члена экипажа к конкретному рейсу (M2M through)."""

    flight = models.ForeignKey(
        Flight,
        on_delete=models.CASCADE,
        related_name="crew_admissions",
        verbose_name="Рейс",
    )
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name="flight_admissions",
        verbose_name="Член экипажа",
    )
    is_admitted = models.BooleanField(default=True, verbose_name="Допущен к рейсу")
    medical_check_passed = models.BooleanField(
        default=True, verbose_name="Предполётный медосмотр пройден"
    )
    checked_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата проверки допуска")
    notes = models.TextField(blank=True, verbose_name="Примечания")

    class Meta:
        verbose_name = "Допуск к рейсу"
        verbose_name_plural = "Допуски к рейсам"
        unique_together = ("flight", "employee")

    def __str__(self):
        state = "Допущен" if self.is_admitted else "Отстранён"
        return f"{self.flight.flight_number} — {self.employee.full_name}: {state}"
