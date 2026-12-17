from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Tour(models.Model):
    """Модель туристического тура."""
    title = models.CharField("Название тура", max_length=200)
    agency = models.CharField("Турагентство / Оператор", max_length=150)
    country = models.CharField("Страна проведения", max_length=100)
    city = models.CharField("Город / Регион", max_length=100)
    description = models.TextField("Описание тура")
    start_date = models.DateField("Дата начала тура")
    end_date = models.DateField("Дата окончания тура")
    price = models.DecimalField("Стоимость (руб.)", max_digits=10, decimal_places=2)
    payment_terms = models.CharField(
        "Условия оплаты",
        max_length=255,
        default="Предоплата 30%, окончательный расчет за 7 дней до заезда"
    )
    capacity = models.PositiveIntegerField("Вместимость группы (чел.)", default=20)
    image_url = models.URLField(
        "Ссылка на фото обложки",
        default="https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=800&q=80"
    )
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        verbose_name = "Тур"
        verbose_name_plural = "Туры"
        ordering = ['start_date', 'title']

    def __str__(self):
        return f"{self.title} ({self.country}, {self.agency})"

    def clean(self):
        errors = {}
        if self.start_date and self.end_date and self.end_date < self.start_date:
            errors["end_date"] = "Окончание тура не может быть раньше начала."
        if self.price is not None and self.price <= 0:
            errors["price"] = "Стоимость должна быть положительной."
        if self.capacity is not None:
            minimum = 1
            if self.pk:
                if transaction.get_connection().in_atomic_block:
                    Tour.objects.select_for_update().get(pk=self.pk)
                minimum = max(1, self.confirmed_reservations_count)
            if self.capacity < minimum:
                errors["capacity"] = f"Вместимость должна быть не меньше {minimum}."
        if errors:
            raise ValidationError(errors)

    @property
    def period(self):
        return f"{self.start_date:%d.%m.%Y} - {self.end_date:%d.%m.%Y}"

    @property
    def has_started(self):
        return self.start_date < timezone.localdate()

    @property
    def duration_days(self) -> int:
        return (self.end_date - self.start_date).days + 1

    @property
    def confirmed_reservations_count(self) -> int:
        return self.reservations.filter(status=Reservation.Status.CONFIRMED).aggregate(
            total_seats=models.Sum('seats')
        )['total_seats'] or 0

    @property
    def available_seats(self) -> int:
        return max(0, self.capacity - self.confirmed_reservations_count)

    @property
    def average_rating(self) -> float:
        avg = self.reviews.aggregate(models.Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else 0.0


class Reservation(models.Model):
    """Модель резервирования (бронирования) тура пользователем."""
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Ожидает подтверждения'
        CONFIRMED = 'CONFIRMED', 'Подтверждено (продано)'
        CANCELLED = 'CANCELLED', 'Отменено'

    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='reservations', verbose_name="Тур")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations', verbose_name="Пользователь")
    seats = models.PositiveIntegerField("Количество туристов", default=1, validators=[MinValueValidator(1)])
    total_price = models.DecimalField("Итоговая стоимость (руб.)", max_digits=12, decimal_places=2, blank=True)
    status = models.CharField("Статус бронирования", max_length=20, choices=Status.choices, default=Status.PENDING)
    customer_phone = models.CharField("Контактный телефон", max_length=30)
    notes = models.TextField("Пожелания / комментарии к бронированию", blank=True)
    created_at = models.DateTimeField("Дата бронирования", auto_now_add=True)
    updated_at = models.DateTimeField("Дата изменения", auto_now=True)

    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"
        ordering = ['-created_at']

    def clean(self):
        if not self.tour_id or not self.seats or self.status == self.Status.CANCELLED:
            return
        tours = Tour.objects
        if transaction.get_connection().in_atomic_block:
            tours = tours.select_for_update()
        tour = tours.get(pk=self.tour_id)
        self.tour = tour
        others = tour.reservations.exclude(pk=self.pk)
        if self.user_id and others.filter(user_id=self.user_id).exclude(status=self.Status.CANCELLED).exists():
            raise ValidationError("У вас уже есть заявка на этот тур. Измените ее в личном кабинете.")
        occupied = others.filter(status=self.Status.CONFIRMED).aggregate(n=models.Sum('seats'))['n'] or 0
        if self.seats > tour.capacity - occupied:
            raise ValidationError({"seats": f"Доступно мест: {tour.capacity - occupied}."})
        if tour.has_started and not Reservation.objects.filter(
            pk=self.pk, tour_id=tour.pk, seats=self.seats, status=self.Status.CONFIRMED
        ).exists():
            raise ValidationError("Бронирование завершено. Тур уже начался.")

    @transaction.atomic
    def save(self, *args, **kwargs):
        previous = Reservation.objects.filter(pk=self.pk).first() if self.pk else None
        self.clean()
        if not previous or previous.seats != self.seats or previous.tour_id != self.tour_id:
            self.total_price = self.tour.price * self.seats
        super().save(*args, **kwargs)

    @transaction.atomic
    def change_status(self, status):
        current = Reservation.objects.select_for_update().get(pk=self.pk)
        current.status = status
        current.save()

    def __str__(self):
        return f"Бронь #{self.id} - {self.user.username} на тур «{self.tour.title}» ({self.get_status_display()})"


class Review(models.Model):
    """Модель отзыва и оценки тура."""
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='reviews', verbose_name="Тур")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews', verbose_name="Автор отзыва")
    travel_period = models.CharField("Даты поездки (период участия)", max_length=100)
    text = models.TextField("Текст отзыва")
    rating = models.PositiveSmallIntegerField(
        "Рейтинг (от 1 до 10)",
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        help_text="Оценка качества тура от 1 до 10"
    )
    created_at = models.DateTimeField("Дата публикации", auto_now_add=True)

    class Meta:
        verbose_name = "Отзыв о туре"
        verbose_name_plural = "Отзывы о турах"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.pk:
            self.travel_period = self.tour.period
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Отзыв от {self.author.username} к «{self.tour.title}» ({self.rating}/10)"
