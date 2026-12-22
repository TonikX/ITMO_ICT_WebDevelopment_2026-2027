from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Booking, Hotel, Review, Room, User

class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "Паспортные данные и контакты",
            {
                "fields": (
                    "phone_number",
                    "passport_series",
                    "passport_number",
                    "home_address",
                    "nationality",
                    "birth_date",
                )
            },
        ),
    )

admin.site.register(User, CustomUserAdmin)
admin.site.register(Hotel)
admin.site.register(Room)
admin.site.register(Booking)
admin.site.register(Review)