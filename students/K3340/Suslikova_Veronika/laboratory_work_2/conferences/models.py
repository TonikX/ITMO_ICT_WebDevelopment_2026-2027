from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify


class Topic(models.Model):
    name = models.CharField("название тематики", max_length=120, unique=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "тематика"
        verbose_name_plural = "тематики"

    def __str__(self):
        return self.name


class Venue(models.Model):
    name = models.CharField("название площадки", max_length=160)
    address = models.CharField("адрес", max_length=255)
    description = models.TextField("описание места проведения", blank=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "место проведения"
        verbose_name_plural = "места проведения"

    def __str__(self):
        return f"{self.name} — {self.address}"


class Conference(models.Model):
    title = models.CharField("название", max_length=200)
    slug = models.SlugField("ссылка", max_length=220, unique=True, blank=True)
    topics = models.ManyToManyField(Topic, related_name="conferences", verbose_name="тематики")
    venue = models.ForeignKey(
        Venue,
        on_delete=models.PROTECT,
        related_name="conferences",
        verbose_name="место проведения",
    )
    start_date = models.DateField("дата начала")
    end_date = models.DateField("дата окончания")
    description = models.TextField("описание")
    participation_conditions = models.TextField("условия участия")
    is_published = models.BooleanField("опубликована", default=True)
    created_at = models.DateTimeField("создана", auto_now_add=True)

    class Meta:
        ordering = ("start_date", "title")
        verbose_name = "конференция"
        verbose_name_plural = "конференции"

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "Дата окончания не может быть раньше даты начала."})

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or "conference"
            candidate = base_slug
            suffix = 2
            while Conference.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{suffix}"
                suffix += 1
            self.slug = candidate
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class SpeakerRegistration(models.Model):
    conference = models.ForeignKey(
        Conference,
        on_delete=models.CASCADE,
        related_name="speaker_registrations",
        verbose_name="конференция",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="speaker_registrations",
        verbose_name="автор",
    )
    paper_title = models.CharField("название доклада", max_length=220)
    abstract = models.TextField("аннотация")
    affiliation = models.CharField("организация автора", max_length=200, blank=True)
    registered_at = models.DateTimeField("дата регистрации", auto_now_add=True)
    recommended_for_publication = models.BooleanField(
        "рекомендован к публикации",
        null=True,
        blank=True,
        help_text="Оставьте пустым, пока доклад не рассмотрен.",
    )
    administrator_note = models.TextField("комментарий администратора", blank=True)

    class Meta:
        ordering = ("conference__start_date", "author__last_name", "author__first_name")
        constraints = [
            models.UniqueConstraint(
                fields=("conference", "author"),
                name="one_speaker_application_per_conference",
            )
        ]
        verbose_name = "регистрация докладчика"
        verbose_name_plural = "регистрации докладчиков"

    def __str__(self):
        return f"{self.author} — {self.paper_title} ({self.conference})"


class ConferenceReview(models.Model):
    conference = models.ForeignKey(
        Conference,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name="конференция",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="conference_reviews",
        verbose_name="комментатор",
    )
    conference_start_date = models.DateField("дата начала конференции")
    conference_end_date = models.DateField("дата окончания конференции")
    text = models.TextField("отзыв")
    rating = models.PositiveSmallIntegerField(
        "оценка",
        validators=(MinValueValidator(1), MaxValueValidator(10)),
    )
    created_at = models.DateTimeField("дата отзыва", auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("conference", "author"),
                name="one_review_per_user_per_conference",
            )
        ]
        verbose_name = "отзыв"
        verbose_name_plural = "отзывы"

    def save(self, *args, **kwargs):
        self.conference_start_date = self.conference.start_date
        self.conference_end_date = self.conference.end_date
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"Отзыв {self.author} о «{self.conference}» ({self.rating}/10)"
