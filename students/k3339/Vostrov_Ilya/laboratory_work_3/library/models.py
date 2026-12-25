from django.conf import settings
from django.db import models
from django.db.models import Q, F
from django.utils import timezone


class Hall(models.Model):
    hall_id = models.BigAutoField(primary_key=True)
    hall_number = models.PositiveIntegerField(unique=True)
    hall_name = models.CharField(max_length=120)
    capacity = models.PositiveIntegerField()

    def __str__(self):
        return self.hall_name


class Author(models.Model):
    author_id = models.BigAutoField(primary_key=True)
    full_name = models.CharField(max_length=200)

    def __str__(self):
        return self.full_name


class Book(models.Model):
    book_id = models.BigAutoField(primary_key=True)
    book_cipher = models.CharField(max_length=50, unique=True)
    title = models.CharField(max_length=250)
    publisher = models.CharField(max_length=150)
    publication_year = models.PositiveIntegerField()
    section = models.CharField(max_length=120)
    authors = models.ManyToManyField(Author, through='BookAuthor', related_name='books', blank=True)

    def __str__(self):
        return self.title


class BookAuthor(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='book_authors')
    author = models.ForeignKey(Author, on_delete=models.PROTECT, related_name='book_authors')
    author_order = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['book', 'author'], name='unique_book_author'),
                       models.UniqueConstraint(fields=['book', 'author_order'], name='unique_author_order')]
        ordering = ['author_order']


class Reader(models.Model):
    EDUCATION = [('primary', 'Начальное'), ('secondary', 'Среднее'), ('higher', 'Высшее')]
    reader_id = models.BigAutoField(primary_key=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True,
                                on_delete=models.SET_NULL, related_name="library_reader")
    card_number = models.CharField(max_length=50, unique=True)
    full_name = models.CharField(max_length=200)
    passport_number = models.CharField(max_length=50, unique=True)
    birth_date = models.DateField()
    address = models.CharField(max_length=250)
    phone = models.CharField(max_length=30)
    education = models.CharField(max_length=12, choices=EDUCATION)
    has_degree = models.BooleanField(default=False)
    last_confirmed_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.full_name


class ReaderHallPeriod(models.Model):
    period_id = models.BigAutoField(primary_key=True)
    reader = models.ForeignKey(Reader, on_delete=models.PROTECT, related_name='periods')
    hall = models.ForeignKey(Hall, on_delete=models.PROTECT, related_name='periods')
    start_at = models.DateTimeField(default=timezone.now)
    end_at = models.DateTimeField(null=True, blank=True)
    start_reason = models.CharField(max_length=20, choices=[('register','Запись'), ('transfer','Перевод')])
    end_reason = models.CharField(max_length=20, blank=True, default='')

    class Meta:
        constraints = [models.UniqueConstraint(fields=['reader'], condition=Q(end_at__isnull=True), name='one_open_period'),
                       models.CheckConstraint(condition=Q(end_at__isnull=True)|Q(end_at__gte=F('start_at')), name='period_dates')]


class StockMovement(models.Model):
    movement_id = models.BigAutoField(primary_key=True)
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name='movements')
    from_hall = models.ForeignKey(Hall, on_delete=models.PROTECT, null=True, blank=True, related_name='outgoing')
    to_hall = models.ForeignKey(Hall, on_delete=models.PROTECT, null=True, blank=True, related_name='incoming')
    quantity = models.PositiveIntegerField()
    event_type = models.CharField(max_length=10, choices=[('receive','Поступление'), ('transfer','Перевод'), ('writeoff','Списание')])
    event_at = models.DateTimeField(default=timezone.now)
    writeoff_reason = models.CharField(max_length=120, blank=True, default='')

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(quantity__gt=0), name='positive_stock_quantity')]


class Loan(models.Model):
    loan_id = models.BigAutoField(primary_key=True)
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name='loans')
    reader = models.ForeignKey(Reader, on_delete=models.PROTECT, related_name='loans')
    hall = models.ForeignKey(Hall, on_delete=models.PROTECT, related_name='loans')
    issued_at = models.DateTimeField(default=timezone.now)
    closed_at = models.DateTimeField(null=True, blank=True)
    close_reason = models.CharField(max_length=20, blank=True, default='')

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(closed_at__isnull=True)|Q(closed_at__gte=F('issued_at')), name='loan_dates')]
