from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator

class Team(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Driver(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='driver'
    )
    full_name = models.CharField(max_length=150)
    team = models.ForeignKey(
        Team,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    car_description = models.TextField()
    description = models.TextField(blank=True)

    experience = models.PositiveIntegerField(
        verbose_name='Опыт участия в гонках (лет)'
    )
    driver_class = models.CharField(
        max_length=50,
        verbose_name='Класс гонщика'
    )

    def __str__(self):
        return self.full_name

class Race(models.Model):
    name = models.CharField(max_length=150)
    date = models.DateField()
    location = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Heat(models.Model):
    race = models.ForeignKey(
        Race,
        on_delete=models.CASCADE,
        related_name='heats'
    )
    number = models.PositiveIntegerField(verbose_name='Номер заезда')
    start_time = models.TimeField(
        null=True,
        blank=True,
        verbose_name='Время начала заезда'
    )
    description = models.TextField(blank=True)

    class Meta:
        unique_together = ('race', 'number')
        ordering = ['number']

    def __str__(self):
        return f'{self.race} — заезд №{self.number}'
    

class Registration(models.Model):
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE)
    race = models.ForeignKey(Race, on_delete=models.CASCADE)
    registration_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('driver', 'race')

    def __str__(self):
        return f'{self.driver} - {self.race}'

class RaceResult(models.Model):
    registration = models.ForeignKey(
        Registration,
        on_delete=models.CASCADE
    )
    heat = models.ForeignKey(
    Heat,
    on_delete=models.CASCADE,
    related_name='results',
    verbose_name='Заезд'
    )
    lap_time = models.DurationField(
        null=True,
        blank=True
    )
    place = models.PositiveIntegerField(
        null=True,
        blank=True
    )
    result_description = models.TextField(blank=True)

    class Meta:
        unique_together = ('registration', 'heat')

    def __str__(self):
        return f'{self.registration} — место {self.place}'

class Comment(models.Model):
    COMMENT_TYPES = [
        ('cooperation', 'Вопрос о сотрудничестве'),
        ('racing', 'Вопрос о гонках'),
        ('other', 'Другое'),
    ]

    race = models.ForeignKey(
        Race,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    text = models.TextField()
    comment_type = models.CharField(
        max_length=20,
        choices=COMMENT_TYPES
    )
    rating = models.PositiveSmallIntegerField(
    validators=[MinValueValidator(1), MaxValueValidator(10)],
    verbose_name='Оценка гонки (от 1 до 10)',
    null=True,
    blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.author} — {self.race}'