from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import migrations, models
from django.db.models import F, Q


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Organization',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(max_length=30, unique=True)),
                ('full_name', models.CharField(max_length=255)),
                ('short_name', models.CharField(max_length=100)),
                ('address', models.CharField(max_length=255)),
                ('bank_number', models.CharField(max_length=50)),
                ('specialization', models.CharField(max_length=120)),
            ],
        ),
        migrations.CreateModel(
            name='Person',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=150)),
                ('age', models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(120)])),
            ],
        ),
        migrations.CreateModel(
            name='RiskCategory',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=50, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='Agent',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=150)),
                ('passport', models.CharField(max_length=50, unique=True)),
                ('phone', models.CharField(max_length=30)),
                ('email', models.EmailField()),
            ],
        ),
        migrations.CreateModel(
            name='EmploymentContract',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.CharField(max_length=40, unique=True)),
                ('agent', models.ForeignKey('insurance.agent', on_delete=models.PROTECT, related_name='employment_contracts')),
                ('signed_at', models.DateField()),
                ('start_date', models.DateField()),
                ('end_date', models.DateField(null=True, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='InsuranceContract',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.CharField(max_length=40, unique=True)),
                ('contract_type', models.CharField(max_length=12, choices=[('individual', 'Индивидуальный'), ('collective', 'Коллективный')])),
                ('agent', models.ForeignKey('insurance.agent', on_delete=models.PROTECT, related_name='contracts')),
                ('organization', models.ForeignKey('insurance.organization', on_delete=models.PROTECT, related_name='contracts', null=True, blank=True)),
                ('person', models.ForeignKey('insurance.person', on_delete=models.PROTECT, related_name='individual_contracts', null=True, blank=True)),
                ('signed_at', models.DateField()),
                ('start_date', models.DateField()),
                ('end_date', models.DateField()),
                ('individual_sum', models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))])),
            ],
        ),
        migrations.CreateModel(
            name='ContractRate',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('contract', models.ForeignKey('insurance.insurancecontract', on_delete=models.CASCADE, related_name='rates')),
                ('category', models.ForeignKey('insurance.riskcategory', on_delete=models.PROTECT, related_name='rates')),
                ('insured_sum', models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])),
            ],
        ),
        migrations.CreateModel(
            name='ContractMember',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('contract', models.ForeignKey('insurance.insurancecontract', on_delete=models.CASCADE, related_name='members')),
                ('person', models.ForeignKey('insurance.person', on_delete=models.PROTECT, related_name='memberships')),
                ('rate', models.ForeignKey('insurance.contractrate', on_delete=models.RESTRICT, related_name='members')),
            ],
        ),
        migrations.CreateModel(
            name='InsuranceCase',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('contract', models.ForeignKey('insurance.insurancecontract', on_delete=models.CASCADE, related_name='cases')),
                ('person', models.ForeignKey('insurance.person', on_delete=models.PROTECT, related_name='insurance_cases')),
                ('event_date', models.DateField()),
                ('reason', models.TextField()),
                ('decision', models.CharField(max_length=10, choices=[('pending', 'На рассмотрении'), ('approved', 'Одобрено'), ('rejected', 'Отказано')], default='pending')),
                ('payout', models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00'))])),
            ],
        ),
        migrations.AddField(model_name='insurancecontract', name='employees', field=models.ManyToManyField('insurance.person', through='insurance.contractmember', related_name='collective_contracts')),
        migrations.AddConstraint(model_name='employmentcontract', constraint=models.CheckConstraint(check=Q(signed_at__lte=F('start_date')), name='employment_signed_before_start')),
        migrations.AddConstraint(model_name='employmentcontract', constraint=models.CheckConstraint(check=Q(end_date__isnull=True) | Q(end_date__gte=F('start_date')), name='employment_valid_dates')),
        migrations.AddConstraint(model_name='insurancecontract', constraint=models.CheckConstraint(check=Q(signed_at__lte=F('start_date'), start_date__lte=F('end_date')), name='insurance_valid_dates')),
        migrations.AddConstraint(model_name='insurancecontract', constraint=models.CheckConstraint(check=Q(contract_type='individual', person__isnull=False, organization__isnull=True, individual_sum__isnull=False, individual_sum__gt=0) | Q(contract_type='collective', organization__isnull=False, person__isnull=True, individual_sum__isnull=True), name='insurance_valid_holder')),
        migrations.AddConstraint(model_name='contractrate', constraint=models.UniqueConstraint(fields=['contract', 'category'], name='unique_contract_category')),
        migrations.AddConstraint(model_name='contractrate', constraint=models.CheckConstraint(check=Q(insured_sum__gt=0), name='rate_positive_sum')),
        migrations.AddConstraint(model_name='contractmember', constraint=models.UniqueConstraint(fields=['contract', 'person'], name='unique_contract_employee')),
        migrations.AddConstraint(model_name='insurancecase', constraint=models.CheckConstraint(check=Q(decision='approved', payout__gt=0) | Q(decision__in=['pending', 'rejected'], payout=0), name='case_valid_payout')),
    ]
