from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q


class Newspaper(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='newspapers')
    title = models.TextField()
    publication_index = models.TextField(unique=True)
    editor_last_name = models.TextField()
    editor_first_name = models.TextField()
    editor_patronymic = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        constraints = [models.CheckConstraint(check=Q(price__gte=0), name='newspaper_price_nonnegative')]

    def __str__(self):
        return self.title


class PrintingHouse(models.Model):
    name = models.TextField()
    address = models.TextField()
    closed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.name


class PostOffice(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='post_offices')
    number = models.TextField(unique=True)
    address = models.TextField()

    def __str__(self):
        return self.number


class NewspaperIssue(models.Model):
    newspaper = models.ForeignKey(Newspaper, on_delete=models.PROTECT, related_name='issues')
    issue_number = models.TextField()
    release_date = models.DateField()
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    printing_houses = models.ManyToManyField(PrintingHouse, through='PrintRun', related_name='issues')

    class Meta:
        unique_together = ('newspaper', 'issue_number', 'release_date')
        constraints = [models.CheckConstraint(check=Q(price__gte=0), name='issue_price_nonnegative')]

    def __str__(self):
        return f'{self.newspaper} № {self.issue_number} от {self.release_date}'


class PrintRun(models.Model):
    STATUSES = [('planned', 'Запланирован'), ('printed', 'Напечатан'), ('cancelled', 'Отменён')]

    issue = models.ForeignKey(NewspaperIssue, on_delete=models.PROTECT, related_name='print_runs')
    printing_house = models.ForeignKey(PrintingHouse, on_delete=models.PROTECT, related_name='print_runs')
    circulation = models.IntegerField(validators=[MinValueValidator(1)])
    planned_print_date = models.DateField()
    printed_at = models.DateTimeField(null=True, blank=True)
    status = models.TextField(choices=STATUSES, default='planned')
    post_offices = models.ManyToManyField(PostOffice, through='Delivery', related_name='print_runs')

    class Meta:
        constraints = [
            models.CheckConstraint(check=Q(circulation__gt=0), name='positive_circulation'),
            models.CheckConstraint(
                check=Q(status='printed', printed_at__isnull=False)
                | Q(status__in=['planned', 'cancelled'], printed_at__isnull=True),
                name='valid_print_time',
            ),
        ]

    def __str__(self):
        return f'{self.issue}, {self.printing_house}, {self.circulation} экз.'


class Delivery(models.Model):
    STATUSES = [('planned', 'Запланирована'), ('delivered', 'Выполнена'), ('cancelled', 'Отменена')]

    print_run = models.ForeignKey(PrintRun, on_delete=models.PROTECT, related_name='deliveries')
    post_office = models.ForeignKey(PostOffice, on_delete=models.PROTECT, related_name='deliveries')
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    planned_delivery_date = models.DateField()
    delivered_at = models.DateTimeField(null=True, blank=True)
    status = models.TextField(choices=STATUSES, default='planned')

    class Meta:
        constraints = [
            models.CheckConstraint(check=Q(quantity__gt=0), name='positive_quantity'),
            models.CheckConstraint(
                check=Q(status='delivered', delivered_at__isnull=False)
                | Q(status__in=['planned', 'cancelled'], delivered_at__isnull=True),
                name='valid_delivery_time',
            ),
        ]
