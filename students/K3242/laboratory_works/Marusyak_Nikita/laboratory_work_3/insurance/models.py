from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import F, Q


class Organization(models.Model):
    code = models.CharField(max_length=30, unique=True)
    full_name = models.CharField(max_length=255)
    short_name = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    bank_number = models.CharField(max_length=50)
    specialization = models.CharField(max_length=120)

    def __str__(self):
        return self.short_name


class Person(models.Model):
    full_name = models.CharField(max_length=150)
    age = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(120)])

    def __str__(self):
        return self.full_name


class RiskCategory(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Agent(models.Model):
    full_name = models.CharField(max_length=150)
    passport = models.CharField(max_length=50, unique=True)
    phone = models.CharField(max_length=30)
    email = models.EmailField()

    def __str__(self):
        return self.full_name


class EmploymentContract(models.Model):
    number = models.CharField(max_length=40, unique=True)
    agent = models.ForeignKey('Agent', on_delete=models.PROTECT, related_name='employment_contracts')
    signed_at = models.DateField()
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(check=Q(signed_at__lte=F('start_date')), name='employment_signed_before_start'),
            models.CheckConstraint(check=Q(end_date__isnull=True) | Q(end_date__gte=F('start_date')), name='employment_valid_dates'),
        ]

    def __str__(self):
        return self.number


class InsuranceContract(models.Model):
    INDIVIDUAL = 'individual'
    COLLECTIVE = 'collective'
    TYPES = [(INDIVIDUAL, 'Индивидуальный'), (COLLECTIVE, 'Коллективный')]

    number = models.CharField(max_length=40, unique=True)
    contract_type = models.CharField(max_length=12, choices=TYPES)
    agent = models.ForeignKey('Agent', on_delete=models.PROTECT, related_name='contracts')
    organization = models.ForeignKey('Organization', on_delete=models.PROTECT, related_name='contracts', null=True, blank=True)
    person = models.ForeignKey('Person', on_delete=models.PROTECT, related_name='individual_contracts', null=True, blank=True)
    signed_at = models.DateField()
    start_date = models.DateField()
    end_date = models.DateField()
    individual_sum = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))])
    employees = models.ManyToManyField('Person', through='ContractMember', related_name='collective_contracts')

    class Meta:
        constraints = [
            models.CheckConstraint(check=Q(signed_at__lte=F('start_date'), start_date__lte=F('end_date')), name='insurance_valid_dates'),
            models.CheckConstraint(check=(Q(contract_type='individual', person__isnull=False, organization__isnull=True, individual_sum__isnull=False, individual_sum__gt=0) | Q(contract_type='collective', organization__isnull=False, person__isnull=True, individual_sum__isnull=True)), name='insurance_valid_holder'),
        ]

    def __str__(self):
        return self.number


class ContractRate(models.Model):
    contract = models.ForeignKey('InsuranceContract', on_delete=models.CASCADE, related_name='rates')
    category = models.ForeignKey('RiskCategory', on_delete=models.PROTECT, related_name='rates')
    insured_sum = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['contract', 'category'], name='unique_contract_category'),
            models.CheckConstraint(check=Q(insured_sum__gt=0), name='rate_positive_sum'),
        ]

    def __str__(self):
        return f'{self.contract}: {self.category}'


class ContractMember(models.Model):
    contract = models.ForeignKey('InsuranceContract', on_delete=models.CASCADE, related_name='members')
    person = models.ForeignKey('Person', on_delete=models.PROTECT, related_name='memberships')
    rate = models.ForeignKey('ContractRate', on_delete=models.RESTRICT, related_name='members')

    class Meta:
        constraints = [models.UniqueConstraint(fields=['contract', 'person'], name='unique_contract_employee')]

    def __str__(self):
        return f'{self.contract}: {self.person}'


class InsuranceCase(models.Model):
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'
    DECISIONS = [(PENDING, 'На рассмотрении'), (APPROVED, 'Одобрено'), (REJECTED, 'Отказано')]

    contract = models.ForeignKey('InsuranceContract', on_delete=models.CASCADE, related_name='cases')
    person = models.ForeignKey('Person', on_delete=models.PROTECT, related_name='insurance_cases')
    event_date = models.DateField()
    reason = models.TextField()
    decision = models.CharField(max_length=10, choices=DECISIONS, default=PENDING)
    payout = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00'))])

    class Meta:
        constraints = [models.CheckConstraint(check=(Q(decision='approved', payout__gt=0) | Q(decision__in=['pending', 'rejected'], payout=0)), name='case_valid_payout')]

    def __str__(self):
        return f'{self.contract}: {self.event_date}'
