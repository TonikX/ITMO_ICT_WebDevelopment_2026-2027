"""Регистрация моделей практики в админ-панели (задание 3 практики 2.1)."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Car, CarOwner, Ownership, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Новые поля пользователя отображаются в админке (практика 2.3)."""

    list_display = (
        'username', 'last_name', 'first_name',
        'nationality', 'passport_number', 'is_staff',
    )
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': ('passport_number', 'home_address', 'nationality'),
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Дополнительная информация', {
            'fields': ('passport_number', 'home_address', 'nationality'),
        }),
    )


class OwnershipInline(admin.TabularInline):
    model = Ownership
    extra = 0


@admin.register(CarOwner)
class CarOwnerAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'nationality', 'passport_number')
    search_fields = ('last_name', 'first_name', 'passport_number')
    list_filter = ('nationality',)


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('brand', 'model_name', 'state_number', 'year')
    list_filter = ('brand', 'year')
    search_fields = ('model_name', 'state_number')
    inlines = (OwnershipInline,)


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ('owner', 'car', 'start_date', 'end_date')
    list_filter = ('start_date', 'end_date')
