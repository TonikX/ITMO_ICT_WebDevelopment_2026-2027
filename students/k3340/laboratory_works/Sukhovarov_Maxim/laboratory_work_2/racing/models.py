from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class CarClass(models.TextChoices):
    D = "D", "D"
    C = "C", "C"
    B = "B", "B"
    A = "A", "A"
    S1 = "S1", "S1"
    S2 = "S2", "S2"
    X = "X", "X"


class Race(models.Model):
    class Status(models.TextChoices):
        UPCOMING = "upcoming", "Регистрация открыта"
        LIVE = "live", "В процессе"
        FINISHED = "finished", "Завершена"

    title = models.CharField("Название", max_length=150)
    location = models.CharField("Место", max_length=150)
    date = models.DateField("Дата гонки")
    discipline = models.CharField("Дисциплина", max_length=80)
    description = models.TextField("Описание")
    status = models.CharField(
        "Статус", max_length=12, choices=Status.choices, default=Status.UPCOMING
    )

    class Meta:
        ordering = ["-date", "-pk"]
        verbose_name = "гонка"
        verbose_name_plural = "Гонки"

    def __str__(self):
        return self.title


class Registration(models.Model):
    race = models.ForeignKey(
        Race,
        on_delete=models.CASCADE,
        related_name="registrations",
        verbose_name="Гонка",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="race_registrations",
        verbose_name="Пользователь",
    )
    full_name = models.CharField("ФИО гонщика", max_length=150)
    team = models.CharField("Команда", max_length=100)
    car_description = models.CharField("Автомобиль и его описание", max_length=250)
    bio = models.TextField("Описание участника")
    experience = models.PositiveSmallIntegerField(
        "Опыт (лет)", validators=[MaxValueValidator(80)]
    )
    car_class = models.CharField(
        "Класс участника", max_length=2, choices=CarClass.choices
    )
    created_at = models.DateTimeField("Создана", auto_now_add=True)

    class Meta:
        ordering = ["full_name", "pk"]
        verbose_name = "регистрация гонщика"
        verbose_name_plural = "Регистрации гонщиков"
        constraints = [
            models.UniqueConstraint(
                fields=["race", "owner", "full_name"], name="unique_driver_registration"
            )
        ]

    def __str__(self):
        return f"{self.full_name} — {self.race}"


class Result(models.Model):
    registration = models.ForeignKey(
        Registration,
        on_delete=models.CASCADE,
        related_name="results",
        verbose_name="Участник",
    )
    run_number = models.PositiveSmallIntegerField(
        "Номер заезда", default=1, validators=[MinValueValidator(1)]
    )
    run_date = models.DateField("Дата заезда")
    elapsed = models.DecimalField(
        "Время (секунды)",
        max_digits=9,
        decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    position = models.PositiveSmallIntegerField(
        "Место в заезде", validators=[MinValueValidator(1)]
    )
    note = models.CharField("Примечание / результат", max_length=150, blank=True)

    class Meta:
        ordering = ["run_number", "position", "elapsed", "pk"]
        verbose_name = "результат заезда"
        verbose_name_plural = "Результаты заездов"
        constraints = [
            models.UniqueConstraint(
                fields=["registration", "run_number"], name="unique_driver_run"
            ),
            models.CheckConstraint(
                condition=models.Q(elapsed__gt=0, position__gte=1, run_number__gte=1),
                name="valid_run_values",
            ),
        ]

    @property
    def formatted_time(self):
        ms = int(self.elapsed * 1000)
        minutes, rest = divmod(ms, 60000)
        seconds, millis = divmod(rest, 1000)
        return f"{minutes:02d}:{seconds:02d}.{millis:03d}"

    def __str__(self):
        return f"{self.registration} / заезд {self.run_number}"


class Comment(models.Model):
    class Kind(models.TextChoices):
        PARTNERSHIP = "partnership", "Вопрос о сотрудничестве"
        RACING = "racing", "Вопрос о гонках"
        OTHER = "other", "Иное"

    race = models.ForeignKey(
        Race, on_delete=models.CASCADE, related_name="comments", verbose_name="Гонка"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="race_comments",
        verbose_name="Автор",
    )
    run_date = models.DateField("Дата заезда")
    text = models.TextField("Комментарий", max_length=2000)
    kind = models.CharField("Тип комментария", max_length=15, choices=Kind.choices)
    rating = models.PositiveSmallIntegerField(
        "Рейтинг", validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    created_at = models.DateTimeField("Опубликован", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "комментарий"
        verbose_name_plural = "Комментарии"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(rating__gte=1, rating__lte=10),
                name="rating_between_1_and_10",
            )
        ]

    def __str__(self):
        return f"{self.author} — {self.race}"
