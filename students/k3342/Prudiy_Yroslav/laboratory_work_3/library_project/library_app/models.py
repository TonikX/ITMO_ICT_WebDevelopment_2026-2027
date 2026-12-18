from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateTimeRangeField, RangeOperators
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class ReadingHall(models.Model):
    hall_number = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=120)
    capacity = models.IntegerField()

    class Meta:
        db_table = "reading_hall"
        constraints = [
            models.CheckConstraint(check=Q(capacity__gt=0), name="hall_positive_capacity")
        ]

    def __str__(self):
        return f"{self.hall_number} — {self.name}"


class Reader(models.Model):
    class Education(models.TextChoices):
        PRIMARY = "primary", "Начальное"
        SECONDARY = "secondary", "Среднее"
        HIGHER = "higher", "Высшее"

    ticket_number = models.CharField(max_length=30, unique=True)
    last_name = models.CharField(max_length=50)
    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, null=True, blank=True)
    passport = models.CharField(max_length=20, unique=True)
    birth_date = models.DateField()
    address = models.CharField(max_length=300)
    phone = models.CharField(max_length=30)
    education = models.CharField(max_length=20, choices=Education.choices)
    academic_degree = models.CharField(max_length=100, null=True, blank=True)
    registered_at = models.DateTimeField(default=timezone.now)
    last_reregistered_at = models.DateTimeField(null=True, blank=True)
    excluded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "reader"
        constraints = [
            models.CheckConstraint(check=Q(education__in=["primary", "secondary", "higher"]),
                                   name="reader_education"),
            models.CheckConstraint(check=Q(last_reregistered_at__gte=F("registered_at")),
                                   name="reader_registration_order"),
            models.CheckConstraint(check=Q(excluded_at__gte=F("registered_at")) &
                                   Q(excluded_at__gte=F("last_reregistered_at")),
                                   name="reader_exclusion_order"),
        ]

    def __str__(self):
        return f"{self.ticket_number} — {self.last_name} {self.first_name}"


class Author(models.Model):
    full_name = models.CharField(max_length=200)

    class Meta:
        db_table = "author"

    def __str__(self):
        return self.full_name


class Book(models.Model):
    title = models.CharField(max_length=300)
    publisher = models.CharField(max_length=200)
    publication_year = models.SmallIntegerField()
    section = models.CharField(max_length=120)
    cipher = models.CharField(max_length=50, unique=True)
    authors = models.ManyToManyField(Author, through="BookAuthor", related_name="books")

    class Meta:
        db_table = "book"
        constraints = [
            models.CheckConstraint(check=Q(publication_year__gt=0), name="book_positive_year")
        ]

    def __str__(self):
        return f"{self.cipher} — {self.title}"


class BookAuthor(models.Model):
    book = models.ForeignKey(Book, on_delete=models.PROTECT)
    author = models.ForeignKey(Author, on_delete=models.PROTECT)

    class Meta:
        db_table = "book_author"
        constraints = [
            models.UniqueConstraint(fields=["book", "author"], name="unique_book_author")
        ]


class BookCopy(models.Model):
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="copies")
    inventory_number = models.CharField(max_length=50, unique=True)
    acquired_at = models.DateTimeField(default=timezone.now)
    written_off_at = models.DateTimeField(null=True, blank=True)
    write_off_reason = models.CharField(max_length=120, null=True, blank=True)

    class Meta:
        db_table = "book_copy"
        constraints = [
            models.CheckConstraint(
                check=Q(written_off_at__isnull=True, write_off_reason__isnull=True) |
                Q(written_off_at__isnull=False, written_off_at__gte=F("acquired_at"),
                  write_off_reason__isnull=False), name="copy_write_off"),
        ]

    def __str__(self):
        return self.inventory_number


def placement_constraints(field):
    period = models.Func(F("started_at"), F("ended_at"), function="TSTZRANGE",
                         output_field=DateTimeRangeField())
    return [
        models.CheckConstraint(check=Q(ended_at__gt=F("started_at")),
                               name=f"{field}_period_order"),
        ExclusionConstraint(name=f"{field}_period_no_overlap", expressions=[
            (field, RangeOperators.EQUAL), (period, RangeOperators.OVERLAPS)
        ]),
    ]


class CopyPlacement(models.Model):
    copy = models.ForeignKey(BookCopy, on_delete=models.PROTECT, related_name="placements")
    hall = models.ForeignKey(ReadingHall, on_delete=models.PROTECT, related_name="copy_placements")
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "copy_placement"
        constraints = placement_constraints("copy")


class ReaderPlacement(models.Model):
    reader = models.ForeignKey(Reader, on_delete=models.PROTECT, related_name="placements")
    hall = models.ForeignKey(ReadingHall, on_delete=models.PROTECT, related_name="reader_placements")
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "reader_placement"
        constraints = placement_constraints("reader")


class BookLoan(models.Model):
    class Reason(models.TextChoices):
        RETURNED = "returned", "Возврат"
        LOST = "lost", "Потеря"
        WRITTEN_OFF = "written_off", "Списание"

    copy = models.ForeignKey(BookCopy, on_delete=models.PROTECT, related_name="loans")
    reader = models.ForeignKey(Reader, on_delete=models.PROTECT, related_name="loans")
    issued_at = models.DateTimeField(default=timezone.now)
    returned_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    close_reason = models.CharField(max_length=20, choices=Reason.choices, null=True, blank=True)

    class Meta:
        db_table = "book_loan"
        constraints = [
            models.UniqueConstraint(fields=["copy"], condition=Q(closed_at__isnull=True),
                                    name="one_open_loan_per_copy"),
            models.CheckConstraint(check=Q(closed_at__gte=F("issued_at")), name="loan_order"),
            models.CheckConstraint(
                check=Q(closed_at__isnull=True, returned_at__isnull=True, close_reason__isnull=True)
                | (Q(closed_at__isnull=False, close_reason__isnull=False) & (
                    Q(close_reason="returned", returned_at__isnull=False,
                      returned_at__gte=F("issued_at"), returned_at__lte=F("closed_at"))
                    | Q(close_reason__in=["lost", "written_off"], returned_at__isnull=True))),
                name="loan_closure"),
        ]
