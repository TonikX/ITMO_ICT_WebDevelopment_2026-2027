from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Hotel(models.Model):
    name = models.CharField(
        max_length=150,
        verbose_name="Название",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_hotels",
        verbose_name="Владелец",
    )
    address = models.CharField(
        max_length=255,
        verbose_name="Адрес",
    )
    description = models.TextField(
        verbose_name="Описание",
    )
    image_url = models.URLField(
        blank=True,
        verbose_name="Ссылка на изображение",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата добавления",
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "Отель"
        verbose_name_plural = "Отели"

    def __str__(self):
        return self.name


class Amenity(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Название",
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "Удобство"
        verbose_name_plural = "Удобства"

    def __str__(self):
        return self.name


class RoomType(models.Model):
    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name="room_types",
        verbose_name="Отель",
    )
    name = models.CharField(
        max_length=100,
        verbose_name="Название типа",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание",
    )
    price_per_night = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Стоимость за ночь",
    )
    capacity = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Вместимость",
    )
    amenities = models.ManyToManyField(
        Amenity,
        blank=True,
        related_name="room_types",
        verbose_name="Удобства",
    )

    class Meta:
        ordering = ("hotel", "price_per_night")
        constraints = [
            models.UniqueConstraint(
                fields=("hotel", "name"),
                name="unique_room_type_per_hotel",
            ),
        ]
        verbose_name = "Тип номера"
        verbose_name_plural = "Типы номеров"

    def __str__(self):
        return f"{self.hotel} — {self.name}"


class Room(models.Model):
    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name="rooms",
        verbose_name="Отель",
    )
    room_type = models.ForeignKey(
        RoomType,
        on_delete=models.PROTECT,
        related_name="rooms",
        verbose_name="Тип номера",
    )
    number = models.CharField(
        max_length=20,
        verbose_name="Номер комнаты",
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Доступен для бронирования",
    )

    class Meta:
        ordering = ("hotel", "number")
        constraints = [
            models.UniqueConstraint(
                fields=("hotel", "number"),
                name="unique_room_number_per_hotel",
            ),
        ]
        verbose_name = "Номер"
        verbose_name_plural = "Номера"

    def clean(self):
        if (
            self.hotel_id
            and self.room_type_id
            and self.room_type.hotel_id != self.hotel_id
        ):
            raise ValidationError(
                "Выбранный тип номера относится к другому отелю."
            )

    def __str__(self):
        return f"{self.hotel} — №{self.number}"
    
class Reservation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Ожидает подтверждения"
        CONFIRMED = "confirmed", "Подтверждено"
        CHECKED_IN = "checked_in", "Гость заселён"
        COMPLETED = "completed", "Проживание завершено"
        CANCELLED = "cancelled", "Отменено"

    guest = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reservations",
        verbose_name="Гость",
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name="reservations",
        verbose_name="Номер",
    )
    check_in_date = models.DateField(
        verbose_name="Дата заезда",
    )
    check_out_date = models.DateField(
        verbose_name="Дата выезда",
    )
    guests_count = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Количество гостей",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Статус",
    )
    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        editable=False,
        verbose_name="Общая стоимость",
    )
    actual_check_in_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Фактическое время заселения",
    )
    actual_check_out_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Фактическое время выселения",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата изменения",
    )

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.CheckConstraint(
                check=models.Q(check_out_date__gt=models.F("check_in_date")),
                name="check_out_after_check_in",
            ),
        ]
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"

    def clean(self):
        if self.check_in_date and self.check_out_date:
            if self.check_out_date <= self.check_in_date:
                raise ValidationError(
                    "Дата выезда должна быть позже даты заезда."
                )

        if self.room_id and self.guests_count:
            if self.guests_count > self.room.room_type.capacity:
                raise ValidationError(
                    "Количество гостей превышает вместимость номера."
                )

        if self.room_id and self.check_in_date and self.check_out_date:
            conflicting = Reservation.objects.filter(
                room=self.room,
                status__in=(
                    self.Status.PENDING,
                    self.Status.CONFIRMED,
                    self.Status.CHECKED_IN,
                ),
                check_in_date__lt=self.check_out_date,
                check_out_date__gt=self.check_in_date,
            ).exclude(pk=self.pk)

            if conflicting.exists():
                raise ValidationError(
                    "Этот номер уже забронирован на выбранные даты."
                )

    def save(self, *args, **kwargs):
        if self.room_id and self.check_in_date and self.check_out_date:
            nights = (self.check_out_date - self.check_in_date).days
            self.total_price = (
                self.room.room_type.price_per_night * nights
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.guest} — {self.room}"
    
class Review(models.Model):
    reservation = models.OneToOneField(
        Reservation,
        on_delete=models.PROTECT,
        related_name="review",
        verbose_name="Бронирование",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reviews",
        verbose_name="Автор",
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name="reviews",
        verbose_name="Номер",
    )
    stay_start = models.DateField(
        verbose_name="Начало проживания",
    )
    stay_end = models.DateField(
        verbose_name="Окончание проживания",
    )
    text = models.TextField(
        verbose_name="Текст отзыва",
    )
    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(10),
        ],
        verbose_name="Оценка",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата публикации",
    )

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.CheckConstraint(
                check=models.Q(rating__gte=1, rating__lte=10),
                name="review_rating_from_1_to_10",
            ),
        ]
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    def clean(self):
        if self.reservation_id:
            if self.author_id != self.reservation.guest_id:
                raise ValidationError(
                    "Автор отзыва должен совпадать с гостем."
                )

            if self.room_id != self.reservation.room_id:
                raise ValidationError(
                    "Отзыв должен относиться к забронированному номеру."
                )

    def __str__(self):
        return f"{self.room} — {self.rating}/10"