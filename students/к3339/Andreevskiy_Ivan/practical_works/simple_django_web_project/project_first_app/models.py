from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.urls import reverse


class CarOwner(AbstractUser):
    first_name = models.CharField('Имя', max_length=30)
    last_name = models.CharField('Фамилия', max_length=30)
    birth_date = models.DateField('Дата рождения', null=True, blank=True)
    passport_number = models.CharField('Номер паспорта', max_length=20)
    home_address = models.CharField('Домашний адрес', max_length=300)
    nationality = models.CharField('Национальность', max_length=100)

    def __str__(self):
        return self.get_full_name() or self.username

    def get_absolute_url(self):
        return reverse('owner_detail', args=[self.pk])

    class Meta:
        verbose_name = 'Автовладелец'
        verbose_name_plural = 'Автовладельцы'


class Car(models.Model):
    registration_number = models.CharField('Государственный номер', max_length=15, unique=True)
    brand = models.CharField('Марка', max_length=20)
    model_name = models.CharField('Модель', max_length=20)
    color = models.CharField('Цвет', max_length=30, blank=True)
    owners = models.ManyToManyField(settings.AUTH_USER_MODEL, through='Ownership', related_name='cars')

    def __str__(self):
        return f'{self.brand} {self.model_name} ({self.registration_number})'

    def get_absolute_url(self):
        return reverse('car_detail', args=[self.pk])

    class Meta:
        verbose_name = 'Автомобиль'
        verbose_name_plural = 'Автомобили'


class Ownership(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ownerships', verbose_name='Владелец')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='ownerships', verbose_name='Автомобиль')
    start_date = models.DateField('Дата начала владения')
    end_date = models.DateField('Дата окончания владения', null=True, blank=True)

    def clean(self):
        super().clean()
        if self.end_date and self.start_date and self.end_date <= self.start_date:
            raise ValidationError({'end_date': 'Окончание должно быть позже начала.'})
        if self.car_id and self.start_date:
            overlaps = Ownership.objects.filter(car_id=self.car_id).exclude(pk=self.pk)
            if self.end_date:
                overlaps = overlaps.filter(start_date__lt=self.end_date)
            if overlaps.filter(Q(end_date__isnull=True) | Q(end_date__gt=self.start_date)).exists():
                raise ValidationError('Период пересекается с другим владением этим автомобилем.')

    def __str__(self):
        return f'{self.owner} — {self.car}'

    class Meta:
        verbose_name = 'Владение'
        verbose_name_plural = 'Владения'
        constraints = [models.CheckConstraint(check=Q(end_date__isnull=True) | Q(end_date__gt=models.F('start_date')), name='ownership_dates_valid')]


class DrivingLicense(models.Model):
    class Category(models.TextChoices):
        A = 'A', 'A — мотоциклы'
        B = 'B', 'B — легковые автомобили'
        C = 'C', 'C — грузовые автомобили'
        D = 'D', 'D — автобусы'
        BE = 'BE', 'BE — легковые с прицепом'
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='licenses', verbose_name='Владелец')
    number = models.CharField('Номер удостоверения', max_length=10, unique=True)
    category = models.CharField('Тип', max_length=10, choices=Category.choices)
    issued_on = models.DateField('Дата выдачи')

    def __str__(self):
        return f'{self.number} ({self.category})'

    class Meta:
        verbose_name = 'Водительское удостоверение'
        verbose_name_plural = 'Водительские удостоверения'
