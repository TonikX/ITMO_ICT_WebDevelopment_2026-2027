from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Race(models.Model):
    title = models.CharField("Название", max_length=100)
    track = models.CharField("Автодром", max_length=100)
    date = models.DateField("Дата гонки")

    class Meta:
        ordering = ["date", "pk"]
        verbose_name = "гонка"
        verbose_name_plural = "гонки"

    def __str__(self):
        return f"{self.title} · {self.date:%d.%m.%Y}"


class Entry(models.Model):
    race = models.ForeignKey(
        Race, on_delete=models.CASCADE, related_name="entries", verbose_name="Гонка"
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="Пользователь"
    )
    name = models.CharField("ФИО гонщика", max_length=120)
    team = models.CharField("Команда", max_length=80)
    car = models.CharField("Автомобиль и его характеристики", max_length=180)
    bio = models.TextField("О гонщике", max_length=600)
    experience = models.PositiveSmallIntegerField(
        "Стаж в годах", validators=[MaxValueValidator(100)]
    )
    category = models.CharField("Класс", max_length=30)

    class Meta:
        unique_together = ("race", "user")
        verbose_name = "заявка"
        verbose_name_plural = "заявки"

    def __str__(self):
        return f"{self.name} · {self.race}"


class Result(models.Model):
    entry = models.ForeignKey(
        Entry, on_delete=models.CASCADE, related_name="results", verbose_name="Заявка"
    )
    heat = models.PositiveSmallIntegerField("Заезд", validators=[MinValueValidator(1)])
    seconds = models.DecimalField(
        "Время, с",
        max_digits=8,
        decimal_places=3,
        validators=[MinValueValidator(0.001)],
    )
    place = models.PositiveSmallIntegerField("Место", validators=[MinValueValidator(1)])

    class Meta:
        unique_together = ("entry", "heat")
        ordering = ["heat", "place", "seconds"]
        verbose_name = "результат"
        verbose_name_plural = "результаты"

    def __str__(self):
        return f"{self.entry.name} · заезд {self.heat} · место {self.place}"


class Review(models.Model):
    race = models.ForeignKey(
        Race, on_delete=models.CASCADE, related_name="reviews", verbose_name="Гонка"
    )
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Автор")
    kind = models.CharField(
        "Тип комментария",
        max_length=12,
        choices=[
            ("partner", "Вопрос о сотрудничестве"),
            ("race", "Вопрос о гонках"),
            ("other", "Иное"),
        ],
    )
    text = models.TextField("Комментарий", max_length=1000)
    rating = models.PositiveSmallIntegerField(
        "Оценка от 1 до 10", validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "отзыв"
        verbose_name_plural = "отзывы"

    def __str__(self):
        return f"{self.author} · {self.rating}/10"
