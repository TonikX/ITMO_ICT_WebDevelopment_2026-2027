from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


def validate_birth_date(value):
    if value > timezone.localdate():
        raise ValidationError("Дата рождения не может быть в будущем.")


def validate_publication_year(value):
    if not 1 <= value <= timezone.localdate().year:
        raise ValidationError("Укажите год издания от 1 до текущего года.")


class Author(models.Model):
    full_name = models.CharField(max_length=255)

    class Meta:
        db_table = "author"
        ordering = ["full_name", "pk"]

    def __str__(self):
        return self.full_name


class Book(models.Model):
    title = models.CharField(max_length=255)
    publisher = models.CharField(max_length=255)
    publication_year = models.SmallIntegerField(validators=[validate_publication_year])
    section = models.CharField(max_length=150)
    book_code = models.CharField(max_length=50, unique=True)
    authors = models.ManyToManyField(Author, through="BookAuthor", related_name="books")

    class Meta:
        db_table = "book"
        ordering = ["title", "pk"]
        constraints = [
            models.CheckConstraint(condition=Q(publication_year__gte=1), name="book_year_positive")
        ]

    def __str__(self):
        return self.title


class BookAuthor(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="author_links")
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="book_links")

    class Meta:
        db_table = "book_author"
        constraints = [
            models.UniqueConstraint(fields=["book", "author"], name="unique_book_author")
        ]


class ReadingRoom(models.Model):
    room_number = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=150)
    capacity = models.IntegerField(validators=[MinValueValidator(1)])

    class Meta:
        db_table = "reading_room"
        ordering = ["room_number", "pk"]
        constraints = [
            models.CheckConstraint(condition=Q(capacity__gt=0), name="room_capacity_positive")
        ]

    def __str__(self):
        return f"{self.room_number} — {self.name}"


class BookCopy(models.Model):
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="copies")
    inventory_number = models.CharField(max_length=50, unique=True)
    received_at = models.DateTimeField(default=timezone.now)
    written_off_at = models.DateTimeField(null=True, blank=True)
    write_off_reason = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = "book_copy"
        ordering = ["inventory_number", "pk"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(written_off_at__isnull=True, write_off_reason__isnull=True)
                    | (Q(written_off_at__isnull=False, written_off_at__gte=F("received_at"),
                         write_off_reason__isnull=False)
                       & ~Q(write_off_reason=""))
                ),
                name="copy_write_off_complete",
            ),
        ]

    def __str__(self):
        return self.inventory_number


class Reader(models.Model):
    class Education(models.TextChoices):
        PRIMARY = "primary", "Начальное"
        SECONDARY = "secondary", "Среднее"
        HIGHER = "higher", "Высшее"

    card_number = models.CharField(max_length=50, unique=True)
    full_name = models.CharField(max_length=255)
    passport_number = models.CharField(max_length=30, unique=True)
    birth_date = models.DateField(validators=[validate_birth_date])
    address = models.CharField(max_length=255)
    phone = models.CharField(max_length=30)
    education = models.CharField(max_length=20, choices=Education.choices)
    has_degree = models.BooleanField(default=False)
    last_reregistered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "reader"
        ordering = ["full_name", "pk"]

    def __str__(self):
        return self.full_name


class Loan(models.Model):
    class Reason(models.TextChoices):
        RETURNED = "returned", "Возврат"
        LOST = "lost", "Утрата"

    reader = models.ForeignKey(Reader, on_delete=models.PROTECT, related_name="loans")
    copy = models.ForeignKey(BookCopy, on_delete=models.PROTECT, related_name="loans")
    issued_at = models.DateTimeField(default=timezone.now)
    closed_at = models.DateTimeField(null=True, blank=True)
    close_reason = models.CharField(max_length=20, choices=Reason.choices, null=True, blank=True)

    class Meta:
        db_table = "loan"
        ordering = ["-issued_at", "-pk"]
        constraints = [
            models.UniqueConstraint(fields=["copy"], condition=Q(closed_at__isnull=True),
                                    name="one_open_loan_per_copy"),
            models.CheckConstraint(
                condition=(
                    Q(closed_at__isnull=True, close_reason__isnull=True)
                    | Q(closed_at__isnull=False, closed_at__gte=F("issued_at"), close_reason__isnull=False,
                        close_reason__in=["returned", "lost"])
                ),
                name="loan_closure_complete",
            ),
        ]


class ReaderRoomHistory(models.Model):
    class Reason(models.TextChoices):
        REGISTRATION = "registration", "Запись"
        TRANSFER = "transfer", "Перевод"

    reader = models.ForeignKey(Reader, on_delete=models.PROTECT, related_name="room_periods")
    room = models.ForeignKey(ReadingRoom, on_delete=models.PROTECT, related_name="reader_periods")
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)
    start_reason = models.CharField(max_length=20, choices=Reason.choices)

    class Meta:
        db_table = "reader_room_history"
        ordering = ["started_at", "pk"]
        constraints = [
            models.UniqueConstraint(fields=["reader"], condition=Q(ended_at__isnull=True),
                                    name="one_open_room_per_reader"),
            models.CheckConstraint(condition=Q(ended_at__gte=F("started_at")) | Q(ended_at__isnull=True),
                                   name="reader_room_period_order"),
        ]


class CopyRoomHistory(models.Model):
    copy = models.ForeignKey(BookCopy, on_delete=models.PROTECT, related_name="room_periods")
    room = models.ForeignKey(ReadingRoom, on_delete=models.PROTECT, related_name="copy_periods")
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "copy_room_history"
        ordering = ["started_at", "pk"]
        constraints = [
            models.UniqueConstraint(fields=["copy"], condition=Q(ended_at__isnull=True),
                                    name="one_open_room_per_copy"),
            models.CheckConstraint(condition=Q(ended_at__gte=F("started_at")) | Q(ended_at__isnull=True),
                                   name="copy_room_period_order"),
        ]
