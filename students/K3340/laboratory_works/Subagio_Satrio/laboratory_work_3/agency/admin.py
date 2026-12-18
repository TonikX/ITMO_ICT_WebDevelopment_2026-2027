"""Регистрация моделей агентства в Django-admin."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    Client,
    Executor,
    Material,
    Order,
    OrderItem,
    PaymentOrder,
    Service,
    ServiceMaterial,
    ServiceType,
    Unit,
    User,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'username', 'last_name', 'first_name', 'role', 'is_staff', 'is_active',
    )
    list_filter = BaseUserAdmin.list_filter + ('role',)
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Профиль', {'fields': ('phone', 'role')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Профиль', {'fields': ('phone', 'role')}),
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'contact_person', 'phone', 'email')
    search_fields = ('company_name', 'contact_person', 'email')


@admin.register(Executor)
class ExecutorAdmin(admin.ModelAdmin):
    list_display = (
        'last_name', 'first_name', 'patronymic', 'position', 'is_active',
    )
    list_filter = ('position', 'is_active')
    search_fields = ('last_name', 'first_name', 'patronymic')


@admin.register(ServiceType)
class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ('name', 'short_name')


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'service_type', 'unit', 'price', 'is_active')
    list_filter = ('service_type', 'unit', 'is_active')
    search_fields = ('code', 'name')


@admin.register(ServiceMaterial)
class ServiceMaterialAdmin(admin.ModelAdmin):
    list_display = ('service', 'material')
    list_filter = ('material',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'client', 'order_date', 'contract_date', 'status', 'total_amount',
    )
    list_filter = ('status', 'order_date')
    search_fields = ('client__company_name', 'note')
    date_hierarchy = 'order_date'
    inlines = (OrderItemInline,)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'order', 'service', 'executor', 'quantity', 'unit_price',
    )
    list_filter = ('service', 'executor')


@admin.register(PaymentOrder)
class PaymentOrderAdmin(admin.ModelAdmin):
    list_display = (
        'number', 'order', 'issued_date', 'amount', 'paid_date', 'is_paid',
    )
    list_filter = ('paid_date', 'issued_date')
    search_fields = ('number', 'order__client__company_name')

    @admin.display(boolean=True, description='Оплачено')
    def is_paid(self, obj):
        return obj.is_paid
