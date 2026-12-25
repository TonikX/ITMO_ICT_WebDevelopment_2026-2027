from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import migrations, models
from django.db.models import F, Q


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='CarOwner',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('first_name', models.CharField(max_length=50)),
                ('last_name', models.CharField(max_length=50)),
                ('birth_date', models.DateField()),
            ],
        ),
        migrations.CreateModel(
            name='Car',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('registration_number', models.CharField(max_length=20, unique=True)),
                ('brand', models.CharField(max_length=50)),
                ('model', models.CharField(max_length=50)),
                ('color', models.CharField(max_length=30)),
            ],
        ),
        migrations.CreateModel(
            name='DriverLicense',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('owner', models.OneToOneField('practice_31.carowner', on_delete=models.CASCADE, related_name='license')),
                ('number', models.CharField(max_length=30, unique=True)),
                ('issue_date', models.DateField()),
                ('category', models.CharField(max_length=10, default='B')),
            ],
        ),
        migrations.CreateModel(
            name='Ownership',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('owner', models.ForeignKey('practice_31.carowner', on_delete=models.CASCADE, related_name='ownerships')),
                ('car', models.ForeignKey('practice_31.car', on_delete=models.CASCADE, related_name='ownerships')),
                ('start_date', models.DateField()),
                ('end_date', models.DateField(null=True, blank=True)),
            ],
        ),
        migrations.AddField(model_name='carowner', name='cars', field=models.ManyToManyField('practice_31.car', through='practice_31.ownership', related_name='owners')),
        migrations.AddConstraint(model_name='ownership', constraint=models.UniqueConstraint(fields=['owner', 'car', 'start_date'], name='practice_unique_ownership')),
    ]
