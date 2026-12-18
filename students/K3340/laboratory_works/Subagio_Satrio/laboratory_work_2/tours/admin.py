"""Регистрация моделей в админ-панели.

Требование задания: администратор подтверждает бронирование тура
средствами Django-admin. Реализовано через admin action — действие
над выделенными записями в списке бронирований.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Reservation, Review, Tour, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Пользователь с добавленными полями (номер паспорта, адрес, национальность).

    Поля добавляются в существующие секции стандартной формы,
    поэтому интерфейс остаётся привычным.
    """

    list_display = (
        'username', 'last_name', 'first_name',
        'nationality', 'is_staff', 'is_superuser',
    )
    list_filter = BaseUserAdmin.list_filter + ('nationality',)

    fieldsets = BaseUserAdmin.fieldsets + (
        (
            'Дополнительная информация',
            {
                'fields': ('passport_number', 'home_address', 'nationality'),
            },
        ),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (
            'Дополнительная информация',
            {
                'fields': ('passport_number', 'home_address', 'nationality'),
            },
        ),
    )


class ReservationInline(admin.TabularInline):
    """Бронирования прямо в карточке тура — удобно для просмотра."""
    model = Reservation
    extra = 0
    fields = ('user', 'people_count', 'status', 'created_at')
    readonly_fields = ('created_at',)
    show_change_link = True


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'agency', 'country', 'start_date', 'end_date',
        'price', 'reservations_count',
    )
    list_filter = ('country', 'agency', 'start_date')
    search_fields = ('name', 'agency', 'description')
    date_hierarchy = 'start_date'
    inlines = (ReservationInline,)
    fieldsets = (
        ('Основное', {
            'fields': ('name', 'agency', 'country', 'description'),
        }),
        ('Период проведения', {
            'fields': ('start_date', 'end_date'),
        }),
        ('Оплата', {
            'fields': ('price', 'payment_terms'),
        }),
    )

    @admin.display(description='Бронирований')
    def reservations_count(self, obj):
        return obj.reservations.count()


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'user', 'tour', 'people_count',
        'status', 'created_at', 'total_price_display',
    )
    list_filter = ('status', 'tour__country', 'created_at')
    search_fields = ('user__username', 'user__last_name', 'tour__name')
    raw_id_fields = ('user', 'tour')
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at',)
    actions = ('confirm_reservations', 'cancel_reservations')

    @admin.display(description='Итого, ₽')
    def total_price_display(self, obj):
        # float() нужен потому, что format_html экранирует аргументы
        # в SafeString, а к SafeString нельзя применить формат ':.2f'.
        return f'{float(obj.total_price):.2f}'

    @admin.action(description='Подтвердить выбранные бронирования')
    def confirm_reservations(self, request, queryset):
        updated = queryset.update(status='confirmed')
        self.message_user(
            request,
            f'Подтверждено бронирований: {updated}',
        )

    @admin.action(description='Отменить выбранные бронирования')
    def cancel_reservations(self, request, queryset):
        updated = queryset.update(status='cancelled')
        self.message_user(
            request,
            f'Отменено бронирований: {updated}',
        )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'tour', 'author', 'rating', 'comment_type',
        'tour_date', 'created_at',
    )
    list_filter = ('rating', 'comment_type', 'tour__country')
    search_fields = ('text', 'author__username', 'tour__name')
    raw_id_fields = ('author', 'tour')
    readonly_fields = ('created_at',)
