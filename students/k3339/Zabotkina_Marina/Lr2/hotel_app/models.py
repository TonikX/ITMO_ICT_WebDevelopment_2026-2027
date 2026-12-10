from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    phone_number = models.CharField(max_length=20, blank=True, null=True, verbose_name="Контактный телефон")
    passport_series = models.CharField(max_length=4, blank=True, null=True, verbose_name="Серия паспорта")
    passport_number = models.CharField(max_length=6, blank=True, null=True, verbose_name="Номер паспорта")
    home_address = models.CharField(max_length=255, blank=True, null=True, verbose_name="Адрес регистрации")
    nationality = models.CharField(max_length=50, blank=True, null=True, verbose_name="Гражданство")
    birth_date = models.DateField(blank=True, null=True, verbose_name="Дата рождения")

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.username})"

class Hotel(models.Model):
    name = models.CharField(max_length=150, verbose_name="Название отеля")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="hotels", verbose_name="Владелец отеля")
    address = models.CharField(max_length=255, verbose_name="Адрес")
    phone_number = models.CharField(max_length=20, verbose_name="Телефон ресепшена")
    description = models.TextField(verbose_name="Описание отеля")

    def __str__(self):
        return self.name


class Room(models.Model):
    ROOM_TYPES = (("ECO", "Эконом"), ("STD_1", "Стандарт (1-местный)"), ("STD_2", "Стандарт (2-местный)"), ("FML", "Семейный"), ("LUX", "Люкс"),)
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="rooms", verbose_name="Отель")
    room_number = models.CharField(max_length=10, verbose_name="Номер комнаты")
    room_type = models.CharField(max_length=10, choices=ROOM_TYPES, verbose_name="Тип номера")
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за сутки (руб.)")
    capacity = models.IntegerField(verbose_name="Вместимость (чел.)")
    amenities = models.TextField(verbose_name="Удобства (Wi-Fi, ТВ, Кондиционер)")

    image_url = models.URLField(blank=True, null=True, verbose_name="Ссылка на фото", default="https://images.pexels.com/photos/164595/pexels-photo-164595.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1")

    def get_photo_url(self):
        if self.image_url and self.image_url.strip():
            return self.image_url.strip()
        return "https://images.pexels.com/photos/164595/pexels-photo-164595.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1"

    def get_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            avg = sum(r.rating for r in reviews) / reviews.count()
            return f"{avg:.1f}"
        return None

    def __str__(self):
        return f"{self.hotel.name} — №{self.room_number} ({self.get_room_type_display()})"


class Booking(models.Model):
    STATUS_CHOICES = (("BOOKED", "Забронировано"), ("CHECKED_IN", "Заселен в отель"), ("CHECKED_OUT", "Выселен из отеля"))
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bookings", verbose_name="Клиент")
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="bookings", verbose_name="Номер")
    check_in_date = models.DateField(verbose_name="Дата заезда")
    check_out_date = models.DateField(verbose_name="Дата выезда")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default="BOOKED", verbose_name="Статус проживания")
    guests_count = models.PositiveIntegerField(default=1, verbose_name="Количество гостей")

    def has_review(self):
        return Review.objects.filter(author=self.user, room=self.room).exists()

    def __str__(self):
        return f"Бронь #{self.id}: {self.user} ({self.room})"


class Review(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(1, 11)]
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Автор")
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="reviews", verbose_name="Номер")
    stay_period = models.CharField(max_length=100, verbose_name="Период проживания")
    text = models.TextField(verbose_name="Текст отзыва")
    rating = models.IntegerField(choices=RATING_CHOICES, verbose_name="Оценка (1-10)")

    def __str__(self):
        return f"Отзыв от {self.author} к {self.room} ({self.rating}/10)"