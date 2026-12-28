from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    Amenity, AmenityInRoom, Hotel, Reservation, Review, Room, RoomType, User,
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # Добавляем свои поля к стандартным разделам админки пользователя.
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительно', {'fields': ('birth_date', 'id_number')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительно', {'fields': ('birth_date', 'id_number')}),
    )
    list_display = ('username', 'first_name', 'last_name', 'email', 'is_staff')


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'address')
    search_fields = ('name', 'owner', 'address')


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ('name',)


class AmenityInRoomInline(admin.TabularInline):
    # Удобства редактируются прямо на странице типа номера.
    model = AmenityInRoom
    extra = 1


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'hotel', 'price', 'capacity')
    list_filter = ('hotel',)
    inlines = [AmenityInRoomInline]


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'room_type')
    list_filter = ('room_type__hotel',)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('user', 'room', 'check_in_date', 'check_out_date', 'status')
    list_filter = ('status', 'room__room_type__hotel')
    search_fields = ('user__username', 'user__last_name', 'room__room_number')
    actions = ['check_in', 'check_out']

    # Заселение и выселение: выделить брони галочками -> выбрать действие.
    @admin.action(description='Заселить выбранных')
    def check_in(self, request, queryset):
        updated = queryset.filter(status=Reservation.Status.BOOKED) \
            .update(status=Reservation.Status.CHECKED_IN)
        self.message_user(request, f'Заселено: {updated}')

    @admin.action(description='Выселить выбранных')
    def check_out(self, request, queryset):
        updated = queryset.filter(status=Reservation.Status.CHECKED_IN) \
            .update(status=Reservation.Status.CHECKED_OUT)
        self.message_user(request, f'Выселено: {updated}')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('reservation', 'rating', 'created_at')
    list_filter = ('rating',)
