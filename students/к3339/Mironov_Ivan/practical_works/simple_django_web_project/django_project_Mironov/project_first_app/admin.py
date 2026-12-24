from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CarOwner, Car, Ownership, DrivingLicense
from .forms import CarOwnerForm, CarOwnerChangeForm


@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    model = CarOwner
    form = CarOwnerChangeForm
    add_form = CarOwnerForm

    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': (
                'birth_date',
                'passport_number',
                'home_address',
                'nationality',
            )
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username',
                'password1',
                'password2',
            ),
        }),
        ('Дополнительная информация', {
            'fields': (
                'email',
                'first_name',
                'last_name',
                'birth_date',
                'passport_number',
                'home_address',
                'nationality',
            ),
        }),
    )

    list_display = (
        'username',
        'first_name',
        'last_name',
        'email',
        'passport_number',
        'nationality',
        'is_staff',
    )


admin.site.register([Car, Ownership, DrivingLicense])