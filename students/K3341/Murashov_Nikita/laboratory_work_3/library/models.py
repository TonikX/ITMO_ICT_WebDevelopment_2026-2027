"""Модели предметной области библиотеки (9 сущностей) и ограничения целостности БД.

Для сохранения истории фонда, регистраций и выдач внешние ключи защищены через
on_delete=PROTECT, а уникальность активных состояний обеспечивается частичными
UniqueConstraint (condition=...) на уровне СУБД.
"""
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class User(AbstractUser):
    """Учётная запись пользователя веб-системы (библиотекарь или читатель)."""

    class Role(models.TextChoices):
        LIBRARIAN = "librarian", "Библиотекарь"
        READER = "reader", "Читатель"

    middle_name = models.CharField("Отчество", max_length=150, blank=True)
    phone = models.CharField("Телефон", max_length=30, blank=True)
    role = models.CharField("Роль", max_length=20, choices=Role.choices, default=Role.READER)

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    @property
    def is_librarian(self) -> bool:
        return self.is_staff or self.is_superuser or self.role == self.Role.LIBRARIAN

    def get_full_name(self) -> str:
        parts = [self.last_name, self.first_name, self.middle_name]
        full = " ".join(p for p in parts if p).strip()
        return full or self.username

    def __str__(self) -> str:
        return self.get_full_name()


class ReadingHall(models.Model):
    """Читальный зал библиотеки."""

    number = models.PositiveIntegerField("Номер зала", unique=True)
    name = models.CharField("Название", max_length=150)
    capacity = models.PositiveIntegerField("Вместимость", validators=[MinValueValidator(1)])

    class Meta:
        ordering = ["number"]
        constraints = [
            models.CheckConstraint(condition=Q(capacity__gt=0), name="reading_hall_capacity_positive"),
        ]
        verbose_name = "читальный зал"
        verbose_name_plural = "читальные залы"

    def __str__(self) -> str:
        return f"Зал №{self.number} — {self.name}"


class Book(models.Model):
    """Библиографическая запись об издании (не физический экземпляр)."""

    title = models.CharField("Название", max_length=250)
    author = models.CharField("Автор(ы)", max_length=250)
    publisher = models.CharField("Издательство", max_length=200)
    year = models.PositiveIntegerField("Год издания")
    section = models.CharField("Раздел", max_length=150)
    cipher = models.CharField("Шифр книги", max_length=64, unique=True)

    class Meta:
        ordering = ["title", "id"]
        verbose_name = "книга"
        verbose_name_plural = "книги"

    def __str__(self) -> str:
        return f"{self.title} ({self.cipher})"


class ReaderCard(models.Model):
    """Читательский билет, связанный с учётной записью User (1:1)."""

    class Education(models.TextChoices):
        PRIMARY = "primary", "Начальное"
        SECONDARY = "secondary", "Среднее"
        HIGHER = "higher", "Высшее"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reader_card",
        verbose_name="Пользователь",
    )
    ticket_number = models.CharField("Номер читательского билета", max_length=50, unique=True)
    passport_number = models.CharField("Номер паспорта", max_length=50, unique=True)
    birth_date = models.DateField("Дата рождения")
    address = models.CharField("Адрес", max_length=300)
    phone = models.CharField("Телефон", max_length=30)
    education = models.CharField("Образование", max_length=20, choices=Education.choices)
    has_academic_degree = models.BooleanField("Наличие учёной степени", default=False)

    class Meta:
        ordering = ["ticket_number"]
        verbose_name = "читательский билет"
        verbose_name_plural = "читательские билеты"

    def __str__(self) -> str:
        return f"Билет {self.ticket_number} ({self.user})"


class LibraryMembership(models.Model):
    """Период регистрации читателя в библиотеке (история сохраняется)."""

    reader = models.ForeignKey(
        ReaderCard,
        on_delete=models.PROTECT,
        related_name="memberships",
        verbose_name="Читательский билет",
    )
    opened_at = models.DateTimeField("Дата записи")
    last_renewed_at = models.DateTimeField("Дата последней перерегистрации", null=True, blank=True)
    closed_at = models.DateTimeField("Дата исключения", null=True, blank=True)

    class Meta:
        ordering = ["-opened_at"]
        # Частичный уникальный индекс: в истории может быть много закрытых регистраций,
        # но одновременно открыта (closed_at IS NULL) — не более одной на читателя.
        constraints = [
            models.UniqueConstraint(
                fields=["reader"],
                condition=Q(closed_at__isnull=True),
                name="unique_active_membership_per_reader",
            ),
        ]
        verbose_name = "регистрация читателя"
        verbose_name_plural = "регистрации читателей"

    @property
    def is_active(self) -> bool:
        return self.closed_at is None

    def __str__(self) -> str:
        status = "активна" if self.is_active else f"закрыта {self.closed_at:%Y-%m-%d}"
        return f"{self.reader.ticket_number} ({status})"


class HallAssignment(models.Model):
    """Период закрепления читателя за конкретным читальным залом в рамках регистрации."""

    membership = models.ForeignKey(
        LibraryMembership,
        on_delete=models.PROTECT,
        related_name="hall_assignments",
        verbose_name="Регистрация",
    )
    hall = models.ForeignKey(
        ReadingHall,
        on_delete=models.PROTECT,
        related_name="hall_assignments",
        verbose_name="Читальный зал",
    )
    started_at = models.DateTimeField("Начало закрепления")
    ended_at = models.DateTimeField("Окончание закрепления", null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]
        # В рамках одной регистрации читатель закреплён не более чем за одним текущим залом.
        constraints = [
            models.UniqueConstraint(
                fields=["membership"],
                condition=Q(ended_at__isnull=True),
                name="unique_active_assignment_per_membership",
            ),
        ]
        verbose_name = "закрепление за залом"
        verbose_name_plural = "закрепления за залами"

    def __str__(self) -> str:
        return f"{self.membership.reader.ticket_number} -> {self.hall}"


class BookCopy(models.Model):
    """Физический экземпляр издания с уникальным инвентарным номером."""

    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name="copies",
        verbose_name="Книга",
    )
    inventory_number = models.CharField("Инвентарный номер", max_length=64, unique=True)
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)

    class Meta:
        ordering = ["inventory_number"]
        verbose_name = "экземпляр книги"
        verbose_name_plural = "экземпляры книг"

    def __str__(self) -> str:
        return f"{self.inventory_number} — {self.book.title}"


class StockMovement(models.Model):
    """Движение физического экземпляра: поступление (to), списание (from), перевод (from -> to)."""

    copy = models.ForeignKey(
        BookCopy,
        on_delete=models.PROTECT,
        related_name="movements",
        verbose_name="Экземпляр",
    )
    from_hall = models.ForeignKey(
        ReadingHall,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="outgoing_movements",
        verbose_name="Из зала",
    )
    to_hall = models.ForeignKey(
        ReadingHall,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="incoming_movements",
        verbose_name="В зал",
    )
    moved_at = models.DateTimeField("Время операции")
    note = models.CharField("Комментарий", max_length=255, blank=True)

    class Meta:
        ordering = ["-moved_at", "-id"]
        # Инварианты журнала движений: указан хотя бы один зал, и перевод невозможен в тот же самый зал.
        constraints = [
            models.CheckConstraint(
                condition=~(Q(from_hall__isnull=True) & Q(to_hall__isnull=True)),
                name="stock_movement_at_least_one_hall",
            ),
            models.CheckConstraint(
                condition=Q(from_hall__isnull=True) | Q(to_hall__isnull=True) | ~Q(from_hall=F("to_hall")),
                name="stock_movement_distinct_halls",
            ),
        ]
        verbose_name = "движение фонда"
        verbose_name_plural = "движения фонда"

    @property
    def movement_type(self) -> str:
        if self.from_hall_id is None and self.to_hall_id is not None:
            return "RECEIPT"
        if self.from_hall_id is not None and self.to_hall_id is None:
            return "WRITE_OFF"
        return "TRANSFER"

    def __str__(self) -> str:
        return f"{self.copy.inventory_number}: {self.movement_type} ({self.moved_at:%Y-%m-%d})"


class BookLoan(models.Model):
    """Выдача физического экземпляра читателю."""

    class CloseReason(models.TextChoices):
        RETURNED = "RETURNED", "Возвращена"
        LOST = "LOST", "Утрачена"

    copy = models.ForeignKey(
        BookCopy,
        on_delete=models.PROTECT,
        related_name="loans",
        verbose_name="Экземпляр",
    )
    reader = models.ForeignKey(
        ReaderCard,
        on_delete=models.PROTECT,
        related_name="loans",
        verbose_name="Читатель",
    )
    hall = models.ForeignKey(
        ReadingHall,
        on_delete=models.PROTECT,
        related_name="loans",
        verbose_name="Зал выдачи",
    )
    issued_at = models.DateTimeField("Дата выдачи")
    closed_at = models.DateTimeField("Дата закрытия", null=True, blank=True)
    close_reason = models.CharField(
        "Причина закрытия",
        max_length=20,
        choices=CloseReason.choices,
        blank=True,
    )

    class Meta:
        ordering = ["-issued_at", "-id"]
        # Частичный уникальный индекс не позволяет выдать один физический экземпляр дважды одновременно.
        constraints = [
            models.UniqueConstraint(
                fields=["copy"],
                condition=Q(closed_at__isnull=True),
                name="unique_open_loan_per_copy",
            ),
        ]
        verbose_name = "выдача книги"
        verbose_name_plural = "выдачи книг"

    @property
    def is_open(self) -> bool:
        return self.closed_at is None

    def __str__(self) -> str:
        state = "на руках" if self.is_open else self.close_reason
        return f"{self.copy.inventory_number} -> {self.reader.ticket_number} ({state})"
