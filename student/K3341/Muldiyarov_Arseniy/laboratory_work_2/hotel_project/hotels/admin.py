from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils import timezone

from .models import User, Amenity, Hotel, RoomType, Room, Reservation, Review


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'email', 'phone', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Данные гостя', {'fields': ('phone', 'birth_date', 'passport')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Данные гостя', {'fields': ('first_name', 'last_name', 'phone', 'birth_date', 'passport')}),
    )


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    search_fields = ('name',)


class RoomTypeInline(admin.TabularInline):
    model = RoomType
    extra = 0
    fields = ('name', 'price', 'capacity')
    show_change_link = True


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'owner', 'stars')
    list_filter = ('city', 'stars')
    search_fields = ('name', 'address', 'owner')
    filter_horizontal = ('amenities',)
    inlines = [RoomTypeInline]


class RoomInline(admin.TabularInline):
    model = Room
    extra = 1


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'hotel', 'price', 'capacity')
    list_filter = ('hotel',)
    filter_horizontal = ('amenities',)
    inlines = [RoomInline]


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('number', 'room_type', 'floor')
    list_filter = ('room_type__hotel',)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'room', 'date_from', 'date_to', 'status', 'checked_in_at', 'checked_out_at')
    list_filter = ('status', 'room__room_type__hotel')
    search_fields = ('user__username', 'user__last_name', 'room__number')
    date_hierarchy = 'date_from'
    actions = ['check_in', 'check_out']

    @admin.action(description='Заселить выбранных гостей')
    def check_in(self, request, queryset):
        count = 0
        for r in queryset:
            if r.status == Reservation.BOOKED:
                r.status = Reservation.CHECKED_IN
                r.checked_in_at = timezone.now()
                r.save()
                count += 1
        self.message_user(request, f'Заселено: {count}')

    @admin.action(description='Выселить выбранных гостей')
    def check_out(self, request, queryset):
        count = 0
        for r in queryset:
            if r.status == Reservation.CHECKED_IN:
                r.status = Reservation.CHECKED_OUT
                r.checked_out_at = timezone.now()
                r.save()
                count += 1
        self.message_user(request, f'Выселено: {count}')

    def save_model(self, request, obj, form, change):
        # если админ руками поставил статус, проставим время
        if obj.status == Reservation.CHECKED_IN and not obj.checked_in_at:
            obj.checked_in_at = timezone.now()
        if obj.status == Reservation.CHECKED_OUT and not obj.checked_out_at:
            obj.checked_out_at = timezone.now()
        super().save_model(request, obj, form, change)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('room', 'author', 'rating', 'stay_from', 'stay_to', 'created_at')
    list_filter = ('rating',)

admin.site.site_header = 'Администрирование отелей'
admin.site.site_title = 'Отели'
