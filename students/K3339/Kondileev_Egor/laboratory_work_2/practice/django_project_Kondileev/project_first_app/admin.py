
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, Car, Ownership, DrivingLicense


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'username',
        'name',
        'surname',
        'passport_number',
        'nationality',
        'is_staff'
    )

    fieldsets = UserAdmin.fieldsets + (
        (
            'Дополнительная информация',
            {
                'fields': (
                    'name',
                    'surname',
                    'passport_number',
                    'home_address',
                    'nationality',
                )
            }
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            'Дополнительная информация',
            {
                'fields': (
                    'name',
                    'surname',
                    'email',
                    'passport_number',
                    'home_address',
                    'nationality',
                )
            }
        ),
    )


admin.site.register(Car)
admin.site.register(Ownership)
admin.site.register(DrivingLicense)
