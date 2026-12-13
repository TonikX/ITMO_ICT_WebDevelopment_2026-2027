from django.contrib import admin, messages
from django.utils import timezone

from .models import Owner, Hotel, Amenity, RoomType, Room, Reservation, Review


@admin.register(Owner)
class OwnerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'email')
    search_fields = ('full_name',)


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'owner', 'address')
    list_filter = ('city',)
    search_fields = ('name', 'address')


admin.site.register(Amenity)
admin.site.register(RoomType)


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('hotel', 'number', 'room_type', 'price', 'capacity')
    list_filter = ('hotel', 'room_type')
    search_fields = ('number', 'hotel__name')
    filter_horizontal = ('amenities',)


@admin.action(description='Заселить выбранных гостей')
def check_in_guests(modeladmin, request, queryset):
    count = queryset.filter(status=Reservation.Status.BOOKED).update(
        status=Reservation.Status.CHECKED_IN, checked_in_at=timezone.now())
    modeladmin.message_user(request, f'Заселено гостей: {count}', messages.SUCCESS)


@admin.action(description='Выселить выбранных гостей')
def check_out_guests(modeladmin, request, queryset):
    count = queryset.filter(status=Reservation.Status.CHECKED_IN).update(
        status=Reservation.Status.CHECKED_OUT, checked_out_at=timezone.now())
    modeladmin.message_user(request, f'Выселено гостей: {count}', messages.SUCCESS)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('user', 'room', 'check_in', 'check_out', 'guests', 'status',
                    'checked_in_at', 'checked_out_at')
    list_filter = ('status', 'room__hotel')
    search_fields = ('user__username', 'user__last_name', 'room__hotel__name')
    actions = [check_in_guests, check_out_guests]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('author', 'room', 'rating', 'stay_from', 'stay_to', 'created_at')
    list_filter = ('rating', 'room__hotel')
    search_fields = ('text', 'author__username')