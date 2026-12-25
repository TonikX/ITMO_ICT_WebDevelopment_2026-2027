from django.db import models
from django.contrib.auth.models import User

class Amenity(models.Model):
    name = models.CharField(max_length=100, verbose_name="Удобство")
    
    def __str__(self):
        return self.name

class Hotel(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название отеля")
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='owned_hotels', verbose_name="Владелец")
    address = models.CharField(max_length=300, verbose_name="Адрес")
    description = models.TextField(verbose_name="Описание")

    def __str__(self):
        return self.name

class Room(models.Model):
    ROOM_TYPES = [('STD', 'Стандарт'), ('LUX', 'Люкс'), ('FAM', 'Семейный')]
    
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='rooms')
    room_type = models.CharField(max_length=3, choices=ROOM_TYPES, verbose_name="Тип номера")
    cost_per_night = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Стоимость/ночь")
    capacity = models.IntegerField(verbose_name="Вместимость")
    amenities = models.ManyToManyField(Amenity, blank=True, verbose_name="Удобства")

    def __str__(self):
        return f"{self.hotel.name} - {self.get_room_type_display()}"

class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('checked_in', 'Заселен'),
        ('checked_out', 'Выселен'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    check_in = models.DateField(verbose_name="Дата заезда")
    check_out = models.DateField(verbose_name="Дата выезда")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} -> {self.room} ({self.check_in} - {self.check_out})"

class Review(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    stay_check_in = models.DateField(verbose_name="Период проживания (заезд)")
    stay_check_out = models.DateField(verbose_name="Период проживания (выезд)")
    text = models.TextField(verbose_name="Текст отзыва")
    rating = models.IntegerField(choices=[(i, str(i)) for i in range(1, 11)], verbose_name="Рейтинг")

    def __str__(self):
        return f"Отзыв от {self.user.username} ({self.rating}/10)"