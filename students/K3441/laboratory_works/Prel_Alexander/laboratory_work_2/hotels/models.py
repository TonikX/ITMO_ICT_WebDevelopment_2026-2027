from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models, transaction
from django.db.models import Q, F
from django.utils import timezone


class Hotel(models.Model):
    name = models.CharField("Название", max_length=120)
    owner_name = models.CharField("Владелец отеля", max_length=150)
    city = models.CharField("Город", max_length=100)
    address = models.CharField("Адрес", max_length=250)
    description = models.TextField("Описание")

    class Meta:
        ordering = ["city", "name", "pk"]
        verbose_name = "отель"
        verbose_name_plural = "отели"

    def __str__(self):
        return self.name


class Amenity(models.Model):
    name = models.CharField("Удобство", max_length=80, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "удобство"
        verbose_name_plural = "удобства"

    def __str__(self):
        return self.name


class Room(models.Model):
    TYPES = [("standard", "Стандарт"), ("studio", "Студия"), ("suite", "Люкс")]
    hotel = models.ForeignKey(
        Hotel, on_delete=models.PROTECT, related_name="rooms", verbose_name="Отель"
    )
    number = models.CharField("Номер комнаты", max_length=20)
    room_type = models.CharField("Тип номера", max_length=20, choices=TYPES)
    price = models.DecimalField(
        "Цена за ночь, ₽", max_digits=10, decimal_places=2, validators=[MinValueValidator(1)]
    )
    capacity = models.PositiveSmallIntegerField(
        "Вместимость", validators=[MinValueValidator(1), MaxValueValidator(20)]
    )
    description = models.TextField("Описание номера")
    amenities = models.ManyToManyField(
        Amenity, verbose_name="Удобства", related_name="rooms", blank=True
    )

    class Meta:
        ordering = ["hotel__name", "number", "pk"]
        verbose_name = "номер"
        verbose_name_plural = "номера"
        constraints = [
            models.UniqueConstraint(fields=["hotel", "number"], name="room_number_per_hotel"),
            models.CheckConstraint(check=Q(price__gte=1), name="room_positive_price"),
            models.CheckConstraint(
                check=Q(capacity__gte=1) & Q(capacity__lte=20), name="room_valid_capacity"
            ),
        ]

    def __str__(self):
        return "{} · №{}".format(self.hotel, self.number)


class Booking(models.Model):
    BOOKED, CHECKED_IN, CHECKED_OUT = "booked", "checked_in", "checked_out"
    STATUSES = [(BOOKED, "Забронировано"), (CHECKED_IN, "Проживает"), (CHECKED_OUT, "Выселен")]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="bookings",
        verbose_name="Гость",
    )
    room = models.ForeignKey(
        Room, on_delete=models.PROTECT, related_name="bookings", verbose_name="Номер"
    )
    check_in = models.DateField("Дата заезда")
    check_out = models.DateField("Дата выезда")
    guests = models.PositiveSmallIntegerField(
        "Количество гостей", default=1, validators=[MinValueValidator(1)]
    )
    status = models.CharField("Состояние", max_length=20, choices=STATUSES, default=BOOKED)
    price_per_night = models.DecimalField(
        "Цена за ночь при бронировании", max_digits=10, decimal_places=2, editable=False
    )
    checked_in_at = models.DateTimeField(
        "Фактическое заселение", null=True, blank=True, editable=False
    )
    checked_out_at = models.DateTimeField(
        "Фактическое выселение", null=True, blank=True, editable=False
    )
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "бронирование"
        verbose_name_plural = "бронирования"
        constraints = [
            models.CheckConstraint(
                check=Q(check_out__gt=F("check_in")), name="booking_valid_dates"
            ),
            models.CheckConstraint(check=Q(guests__gte=1), name="booking_positive_guests"),
        ]

    @property
    def nights(self):
        return (self.check_out - self.check_in).days

    @property
    def total_price(self):
        return self.nights * self.price_per_night

    def clean(self):
        super().clean()
        if self.check_in and self.check_out and self.check_out <= self.check_in:
            raise ValidationError({"check_out": "Выезд должен быть позже заезда."})
        if self.room_id and self.guests and self.guests > self.room.capacity:
            raise ValidationError(
                {"guests": "В номере доступно мест: {}.".format(self.room.capacity)}
            )
        if self.room_id and self.check_in and self.check_out:
            # Полуоткрытый интервал [заезд, выезд): в день выезда можно заселиться снова.
            overlaps = Booking.objects.filter(
                room_id=self.room_id, check_in__lt=self.check_out, check_out__gt=self.check_in
            ).exclude(pk=self.pk)
            if overlaps.exists():
                raise ValidationError("Этот номер уже занят на выбранные даты.")
        previous = Booking.objects.filter(pk=self.pk).first() if self.pk else None
        if previous:
            allowed = {
                self.BOOKED: [self.BOOKED, self.CHECKED_IN],
                self.CHECKED_IN: [self.CHECKED_IN, self.CHECKED_OUT],
                self.CHECKED_OUT: [self.CHECKED_OUT],
            }
            if self.status not in allowed[previous.status]:
                raise ValidationError(
                    {"status": "Допустимый порядок: бронирование → заселение → выселение."}
                )
            if previous.status != self.BOOKED:
                immutable = [
                    "user_id",
                    "room_id",
                    "check_in",
                    "check_out",
                    "guests",
                    "price_per_night",
                ]
                if any(getattr(previous, field) != getattr(self, field) for field in immutable):
                    raise ValidationError("После заселения нельзя менять условия бронирования.")
            if previous.status == self.BOOKED and self.status == self.CHECKED_IN:
                if not self.check_in <= timezone.localdate() < self.check_out:
                    raise ValidationError(
                        {"status": "Заселение доступно только в период бронирования."}
                    )
        elif self.status != self.BOOKED:
            raise ValidationError(
                {"status": "Сначала создайте бронирование, затем заселите гостя."}
            )

    def save(self, *args, **kwargs):
        with transaction.atomic():
            # Единая блокировка комнаты сериализует конкурирующие бронирования.
            self.room = Room.objects.select_for_update().get(pk=self.room_id)
            previous = Booking.objects.filter(pk=self.pk).first() if self.pk else None
            if not previous:
                self.price_per_night = self.room.price
            elif previous.room_id != self.room_id:
                self.price_per_night = self.room.price
            if self.status == self.CHECKED_IN and previous and previous.status == self.BOOKED:
                self.checked_in_at = timezone.now()
            if self.status == self.CHECKED_OUT and previous and previous.status == self.CHECKED_IN:
                self.checked_out_at = timezone.now()
            self.full_clean()
            super().save(*args, **kwargs)

    def __str__(self):
        return "Бронь №{} · {} · {}".format(self.pk or "новая", self.user, self.room)


class Review(models.Model):
    room = models.ForeignKey(
        Room, on_delete=models.CASCADE, related_name="reviews", verbose_name="Номер"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reviews",
        verbose_name="Автор",
    )
    stay_start = models.DateField("Начало проживания")
    stay_end = models.DateField("Окончание проживания")
    text = models.TextField("Отзыв", max_length=3000)
    rating = models.PositiveSmallIntegerField(
        "Оценка от 1 до 10", validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    created_at = models.DateTimeField("Опубликован", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "отзыв"
        verbose_name_plural = "отзывы"
        constraints = [
            models.CheckConstraint(
                check=Q(rating__gte=1) & Q(rating__lte=10), name="review_rating_range"
            ),
            models.CheckConstraint(
                check=Q(stay_end__gt=F("stay_start")), name="review_valid_dates"
            ),
        ]

    def clean(self):
        super().clean()
        if self.stay_start and self.stay_end and self.stay_end <= self.stay_start:
            raise ValidationError({"stay_end": "Окончание должно быть позже начала."})
        if self.stay_end and self.stay_end > timezone.localdate():
            raise ValidationError({"stay_end": "Отзыв можно оставить о завершившемся проживании."})

    def __str__(self):
        return "{} · {}/10".format(self.room, self.rating)
