from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Topic(models.Model):
    name = models.CharField('Тематика', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Тематика'
        verbose_name_plural = 'Тематики'
        ordering = ['name']

    def __str__(self):
        return self.name


class Conference(models.Model):
    title = models.CharField('Название конференции', max_length=200)
    topics = models.ManyToManyField(Topic, verbose_name='Тематики', related_name='conferences')
    location = models.CharField('Место проведения', max_length=200)
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания')
    description = models.TextField('Описание конференции')
    location_description = models.TextField('Описание места проведения')
    participation_terms = models.TextField('Условия участия')

    class Meta:
        verbose_name = 'Конференция'
        verbose_name_plural = 'Конференции'
        ordering = ['start_date']

    def __str__(self):
        return self.title


class Registration(models.Model):
    STATUS_CHOICES = (
        ('pending', 'На рассмотрении'),
        ('recommended', 'Рекомендован к публикации'),
        ('not_recommended', 'Не рекомендован к публикации'),
    )

    conference = models.ForeignKey(
        Conference,
        on_delete=models.CASCADE,
        related_name='registrations',
        verbose_name='Конференция',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='registrations',
        verbose_name='Автор',
    )
    talk_title = models.CharField('Тема доклада', max_length=250)
    abstract = models.TextField('Аннотация выступления')
    publication_status = models.CharField(
        'Результат выступления',
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
    )
    created_at = models.DateTimeField('Дата регистрации', auto_now_add=True)

    class Meta:
        verbose_name = 'Регистрация на выступление'
        verbose_name_plural = 'Регистрации на выступления'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author.username} — {self.talk_title}'


class Review(models.Model):
    conference = models.ForeignKey(
        Conference,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Конференция',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Комментатор',
    )
    conference_start_date = models.DateField('Дата начала конференции')
    conference_end_date = models.DateField('Дата окончания конференции')
    text = models.TextField('Текст комментария')
    rating = models.PositiveSmallIntegerField(
        'Рейтинг (1-10)',
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author.username} — {self.conference.title} ({self.rating}/10)'