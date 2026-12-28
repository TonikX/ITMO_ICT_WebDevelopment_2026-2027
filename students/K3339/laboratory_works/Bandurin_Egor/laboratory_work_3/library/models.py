from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class Author(models.Model):
    full_name = models.TextField()

    class Meta:
        db_table = "author"

    def __str__(self):
        return self.full_name


class Book(models.Model):
    title = models.TextField()
    publisher = models.TextField()
    publication_year = models.SmallIntegerField()
    section = models.TextField()
    cipher = models.TextField(unique=True)
    authors = models.ManyToManyField(Author, through="BookAuthor", related_name="books")

    class Meta:
        db_table = "book"
        constraints = [
            models.CheckConstraint(condition=Q(publication_year__gte=1), name="valid_year"),
        ]

    def __str__(self):
        return self.title


class BookAuthor(models.Model):
    author = models.ForeignKey(Author, on_delete=models.PROTECT, related_name="authorships")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="authorships")

    class Meta:
        db_table = "book_author"
        constraints = [
            models.UniqueConstraint(fields=["author", "book"], name="unique_authorship"),
        ]


class BookCopy(models.Model):
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="copies")
    inventory_number = models.TextField(unique=True)

    class Meta:
        db_table = "book_copy"

    def __str__(self):
        return self.inventory_number


class ReadingHall(models.Model):
    number = models.TextField(unique=True)
    name = models.TextField()
    capacity = models.IntegerField()

    class Meta:
        db_table = "reading_hall"
        constraints = [
            models.CheckConstraint(condition=Q(capacity__gt=0), name="positive_capacity"),
        ]

    def __str__(self):
        return self.name


class Reader(models.Model):
    class Education(models.TextChoices):
        PRIMARY = "primary", "Начальное"
        SECONDARY = "secondary", "Среднее"
        HIGHER = "higher", "Высшее"

    ticket_number = models.TextField(unique=True)
    passport_number = models.TextField(unique=True)
    last_name = models.TextField()
    first_name = models.TextField()
    middle_name = models.TextField(null=True, blank=True)
    birth_date = models.DateField()
    address = models.TextField()
    phone = models.TextField()
    education_level = models.TextField(choices=Education)
    has_academic_degree = models.BooleanField(default=False)
    last_renewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "reader"

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class HallPeriod(models.Model):
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True
        constraints = [
            models.CheckConstraint(
                condition=Q(ended_at__isnull=True) | Q(ended_at__gt=F("started_at")),
                name="%(class)s_valid_dates",
            ),
        ]


class ReaderHallPeriod(HallPeriod):
    class Entry(models.TextChoices):
        REGISTRATION = "registration", "Запись в библиотеку"
        TRANSFER = "transfer", "Перевод"

    reader = models.ForeignKey(Reader, on_delete=models.PROTECT, related_name="periods")
    hall = models.ForeignKey(ReadingHall, on_delete=models.PROTECT, related_name="reader_periods")
    entry_reason = models.TextField(choices=Entry)

    class Meta(HallPeriod.Meta):
        db_table = "reader_hall_period"
        constraints = HallPeriod.Meta.constraints + [
            models.UniqueConstraint(
                fields=["reader"], condition=Q(ended_at__isnull=True), name="one_hall_per_reader"
            ),
        ]


class CopyHallPeriod(HallPeriod):
    class End(models.TextChoices):
        TRANSFER = "transfer", "Перевод"
        WORN = "worn", "Износ"
        LOST = "lost", "Утрата"

    copy = models.ForeignKey(BookCopy, on_delete=models.PROTECT, related_name="periods")
    hall = models.ForeignKey(ReadingHall, on_delete=models.PROTECT, related_name="copy_periods")
    end_reason = models.TextField(choices=End, null=True, blank=True)

    class Meta(HallPeriod.Meta):
        db_table = "copy_hall_period"
        constraints = HallPeriod.Meta.constraints + [
            models.UniqueConstraint(
                fields=["copy"], condition=Q(ended_at__isnull=True), name="one_hall_per_copy"
            ),
            models.CheckConstraint(
                condition=Q(ended_at__isnull=True, end_reason__isnull=True)
                | Q(ended_at__isnull=False, end_reason__isnull=False),
                name="copy_end_reason_required",
            ),
        ]


class Loan(models.Model):
    class Close(models.TextChoices):
        RETURNED = "returned", "Возврат"
        LOST = "lost", "Утрата"

    reader = models.ForeignKey(Reader, on_delete=models.PROTECT, related_name="loans")
    copy = models.ForeignKey(BookCopy, on_delete=models.PROTECT, related_name="loans")
    issued_at = models.DateTimeField(default=timezone.now)
    closed_at = models.DateTimeField(null=True, blank=True)
    close_reason = models.TextField(choices=Close, null=True, blank=True)

    class Meta:
        db_table = "loan"
        constraints = [
            models.UniqueConstraint(
                fields=["copy"], condition=Q(closed_at__isnull=True), name="one_active_loan"
            ),
            models.CheckConstraint(
                condition=Q(closed_at__isnull=True, close_reason__isnull=True)
                | Q(closed_at__gte=F("issued_at"), closed_at__isnull=False,
                    close_reason__isnull=False),
                name="valid_loan_closure",
            ),
        ]
