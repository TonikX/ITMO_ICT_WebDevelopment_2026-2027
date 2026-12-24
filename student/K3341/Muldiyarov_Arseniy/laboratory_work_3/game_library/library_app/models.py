from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q, F
from django.utils import timezone


class Studio(models.Model):
    name = models.CharField(max_length=150, unique=True)
    country = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Platform(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Game(models.Model):
    studio = models.ForeignKey(Studio, on_delete=models.PROTECT, related_name='games')
    title = models.CharField(max_length=150)
    description = models.TextField()
    genres = models.ManyToManyField(Genre, through='GameGenre', related_name='games')
    platforms = models.ManyToManyField(Platform, through='GamePlatform', related_name='games')

    def __str__(self):
        return self.title


class GameGenre(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='genre_links')
    genre = models.ForeignKey(Genre, on_delete=models.CASCADE, related_name='game_links')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['game', 'genre'], name='unique_game_genre'),
        ]


class GamePlatform(models.Model):
    game = models.ForeignKey(Game, on_delete=models.PROTECT, related_name='releases')
    platform = models.ForeignKey(Platform, on_delete=models.PROTECT, related_name='releases')
    release_date = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['game', 'platform'], name='unique_game_platform'),
        ]

    def __str__(self):
        return f'{self.game} ({self.platform})'


class LibraryEntry(models.Model):
    class Status(models.TextChoices):
        PLANNED = 'planned', 'В планах'
        PLAYING = 'playing', 'В процессе'
        COMPLETED = 'completed', 'Пройдена'
        DROPPED = 'dropped', 'Заброшена'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='library_entries')
    game_platform = models.ForeignKey(GamePlatform, on_delete=models.PROTECT,
                                      related_name='library_entries')
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PLANNED)
    minutes = models.PositiveIntegerField(default=0)
    rating = models.SmallIntegerField(null=True, blank=True,
                                      validators=[MinValueValidator(1), MaxValueValidator(10)])
    added_on = models.DateField(default=timezone.localdate, editable=False)
    completed_on = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'game_platform'], name='unique_user_release'),
            models.CheckConstraint(condition=Q(status__in=['planned', 'playing', 'completed', 'dropped']),
                                   name='valid_entry_status'),
            models.CheckConstraint(condition=Q(minutes__gte=0), name='nonnegative_minutes'),
            models.CheckConstraint(condition=Q(rating__isnull=True) | Q(rating__range=(1, 10)),
                                   name='rating_1_to_10'),
            models.CheckConstraint(
                condition=(Q(status='completed', completed_on__isnull=False,
                             completed_on__gte=F('added_on')) |
                           (~Q(status='completed') & Q(completed_on__isnull=True))),
                name='valid_completion_date',
            ),
        ]
