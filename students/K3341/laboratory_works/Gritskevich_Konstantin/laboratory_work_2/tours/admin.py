from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from .formatting import money
from .models import Tour, Reservation, Review


admin.site.site_header = 'VoyageElite'
admin.site.index_title = 'Управление'
admin.site.enable_nav_sidebar = False


class TourRelatedAdmin(admin.ModelAdmin):

    @admin.display(description='Тур', ordering='tour__title')
    def trip(self, obj):
        return obj.tour.title


def update_status(modeladmin, request, queryset, status):
    updated = 0
    for reservation in queryset.order_by('pk'):
        try:
            reservation.change_status(status)
            updated += 1
        except ValidationError as exc:
            modeladmin.message_user(request, f"№{reservation.pk}: {', '.join(exc.messages)}", messages.ERROR)
    modeladmin.message_user(request, f"Обновлено заявок: {updated}.")


@admin.action(description="Подтвердить выбранные резервирования", permissions=["change"])
def confirm_reservations(modeladmin, request, queryset):
    update_status(modeladmin, request, queryset, Reservation.Status.CONFIRMED)


@admin.action(description="Отменить выбранные резервирования", permissions=["change"])
def cancel_reservations(modeladmin, request, queryset):
    update_status(modeladmin, request, queryset, Reservation.Status.CANCELLED)


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ('title', 'country', 'dates', 'amount', 'places')

    @admin.display(description='Цена', ordering='price')
    def amount(self, obj):
        return money(obj.price) + ' ₽'

    @admin.display(description='Мест', ordering='capacity')
    def places(self, obj):
        return obj.capacity

    @admin.display(description='Даты', ordering='start_date')
    def dates(self, obj):
        return obj.period

    list_filter = ('country', 'agency', 'start_date')
    search_fields = ('title', 'country', 'city', 'agency', 'description')
    ordering = ('start_date',)


@admin.register(Reservation)
class ReservationAdmin(TourRelatedAdmin):
    readonly_fields = ("amount",)
    exclude = ("total_price",)
    list_select_related = ('tour', 'user')
    list_display = ('id', 'trip', 'user', 'places', 'amount', 'state')
    list_display_links = ('id', 'trip')

    @admin.display(description='Мест', ordering='seats')
    def places(self, obj):
        return obj.seats

    @admin.display(description='Сумма', ordering='total_price')
    def amount(self, obj):
        return money(obj.total_price) + " ₽" if obj.total_price is not None else "-"

    @admin.display(description='Статус', ordering='status')
    def state(self, obj):
        return {'CONFIRMED': 'Подтверждена', 'PENDING': 'Ожидает', 'CANCELLED': 'Отменена'}[obj.status]

    list_filter = ('status', 'tour__country', 'created_at')
    search_fields = ('tour__title', 'user__username', 'customer_phone', 'notes')
    actions = [confirm_reservations, cancel_reservations]
    ordering = ('-created_at',)


@admin.register(Review)
class ReviewAdmin(TourRelatedAdmin):
    list_select_related = ("tour", "author")
    readonly_fields = ("travel_period",)
    list_display = ('id', 'trip', 'author', 'rating', 'travel_period')
    list_filter = ('rating', 'tour__country')
    search_fields = ('tour__title', 'author__username', 'text')
    ordering = ('-created_at',)
