# admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, DriverLicense, Car, Ownership

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'passport_number', 'nationality')
    
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': ('passport_number', 'home_address', 'nationality'),
        }),
    )

admin.site.register(DriverLicense)
admin.site.register(Car)
admin.site.register(Ownership)